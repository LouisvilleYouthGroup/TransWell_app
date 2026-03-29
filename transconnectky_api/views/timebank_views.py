from rest_framework import viewsets, mixins, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction as db_transaction
from django.db.models import Sum, Q
from django.utils import timezone

from ..models import (
    ServiceExchange, TimeWallet, TimeTransaction, Dispute,
)
from ..serializers import (
    ServiceExchangeSerializer, TimeWalletSerializer,
    TimeTransactionSerializer, DisputeSerializer, TransferSerializer,
)


def _get_or_create_wallet(user):
    wallet, _ = TimeWallet.objects.get_or_create(user=user)
    return wallet


def _post_ledger_entries(exchange, actor):
    """
    Atomically create debit + credit transactions and update wallets.
    Called when both sides have confirmed an exchange.
    """
    minutes = exchange.actual_minutes or exchange.agreed_minutes
    provider_wallet = _get_or_create_wallet(exchange.provider)
    receiver_wallet = _get_or_create_wallet(exchange.receiver)

    with db_transaction.atomic():
        # Credit the provider
        TimeTransaction.objects.create(
            exchange=exchange,
            wallet=provider_wallet,
            direction='credit',
            minutes=minutes,
            status='posted',
            reason='service_completion',
            created_by=actor,
        )
        provider_wallet.balance_minutes += minutes
        provider_wallet.lifetime_earned_minutes += minutes
        provider_wallet.save(update_fields=[
            'balance_minutes', 'lifetime_earned_minutes', 'updated_at',
        ])

        # Debit the receiver
        TimeTransaction.objects.create(
            exchange=exchange,
            wallet=receiver_wallet,
            direction='debit',
            minutes=minutes,
            status='posted',
            reason='service_completion',
            created_by=actor,
        )
        receiver_wallet.balance_minutes -= minutes
        receiver_wallet.lifetime_spent_minutes += minutes
        receiver_wallet.save(update_fields=[
            'balance_minutes', 'lifetime_spent_minutes', 'updated_at',
        ])

        exchange.completion_state = 'approved'
        exchange.ended_at = timezone.now()
        exchange.listing.status = 'completed'
        exchange.listing.save(update_fields=['status'])
        exchange.save(update_fields=['completion_state', 'ended_at', 'updated_at'])


# ──────────────────────────────────────────────────────────────────────
# Exchange workflow
# ──────────────────────────────────────────────────────────────────────

class ExchangeViewSet(
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Read + workflow actions on exchanges.

    GET  /api/exchanges/                      — list exchanges involving current user
    GET  /api/exchanges/{id}/                 — detail
    POST /api/exchanges/{id}/start/           — mark in_progress
    POST /api/exchanges/{id}/complete/        — submit completion with actual_minutes
    POST /api/exchanges/{id}/confirm/         — second party confirms
    POST /api/exchanges/{id}/dispute/         — open dispute
    """
    serializer_class = ServiceExchangeSerializer

    def get_queryset(self):
        user = self.request.user
        return ServiceExchange.objects.filter(
            Q(provider=user) | Q(receiver=user)
        ).select_related('listing', 'provider', 'receiver')

    # ── start ─────────────────────────────────────────────────────────
    @action(detail=True, methods=['post'], url_path='start')
    def start(self, request, pk=None):
        exchange = self.get_object()
        if exchange.completion_state != 'pending_confirmation':
            return Response(
                {'detail': 'Exchange cannot be started in its current state.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        exchange.started_at = timezone.now()
        exchange.listing.status = 'in_progress'
        exchange.listing.save(update_fields=['status'])
        exchange.save(update_fields=['started_at', 'updated_at'])
        return Response(ServiceExchangeSerializer(exchange).data)

    # ── complete ──────────────────────────────────────────────────────
    @action(detail=True, methods=['post'], url_path='complete')
    def complete(self, request, pk=None):
        exchange = self.get_object()
        user = request.user

        if exchange.completion_state not in ('pending_confirmation',):
            return Response(
                {'detail': 'Exchange is not awaiting completion.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        actual_minutes = request.data.get('actual_minutes', exchange.agreed_minutes)
        exchange.actual_minutes = int(actual_minutes)

        # record who completed first
        if user == exchange.provider:
            exchange.completion_state = 'provider_confirmed'
        elif user == exchange.receiver:
            exchange.completion_state = 'receiver_confirmed'
        else:
            return Response(
                {'detail': 'You are not part of this exchange.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        exchange.save(update_fields=['actual_minutes', 'completion_state', 'updated_at'])
        return Response(ServiceExchangeSerializer(exchange).data)

    # ── confirm (second party) ────────────────────────────────────────
    @action(detail=True, methods=['post'], url_path='confirm')
    def confirm(self, request, pk=None):
        exchange = self.get_object()
        user = request.user

        valid_transitions = {
            'provider_confirmed': exchange.receiver,
            'receiver_confirmed': exchange.provider,
        }
        expected_user = valid_transitions.get(exchange.completion_state)
        if expected_user is None:
            return Response(
                {'detail': 'Exchange is not awaiting confirmation.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if user != expected_user:
            return Response(
                {'detail': 'It is not your turn to confirm.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Both confirmed – post ledger entries atomically
        _post_ledger_entries(exchange, actor=user)
        return Response(ServiceExchangeSerializer(exchange).data)

    # ── dispute ───────────────────────────────────────────────────────
    @action(detail=True, methods=['post'], url_path='dispute')
    def dispute(self, request, pk=None):
        exchange = self.get_object()
        user = request.user

        if user not in (exchange.provider, exchange.receiver):
            return Response(
                {'detail': 'You are not part of this exchange.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        if exchange.completion_state == 'approved':
            return Response(
                {'detail': 'Cannot dispute an already-approved exchange.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reason_code = request.data.get('reason_code', 'other')
        notes = request.data.get('notes', '')
        dispute = Dispute.objects.create(
            exchange=exchange,
            raised_by=user,
            reason_code=reason_code,
            notes=notes,
        )
        exchange.completion_state = 'disputed'
        exchange.save(update_fields=['completion_state', 'updated_at'])
        return Response(DisputeSerializer(dispute).data, status=status.HTTP_201_CREATED)


# ──────────────────────────────────────────────────────────────────────
# Wallet & Ledger
# ──────────────────────────────────────────────────────────────────────

class TimeWalletView(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    GET /api/timebank/wallet/ — current user's wallet.
    """
    serializer_class = TimeWalletSerializer

    def get_object(self):
        return _get_or_create_wallet(self.request.user)

    def list(self, request, *args, **kwargs):
        """Allow GET on the list endpoint to return the single wallet."""
        instance = self.get_object()
        return Response(self.get_serializer(instance).data)


class TimeTransactionViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    GET /api/timebank/transactions/ — paginated ledger for current user.
    Filters: ?status=posted&from=2025-01-01&to=2025-12-31
    """
    serializer_class = TimeTransactionSerializer

    def get_queryset(self):
        wallet = _get_or_create_wallet(self.request.user)
        qs = TimeTransaction.objects.filter(wallet=wallet)

        tx_status = self.request.query_params.get('status')
        date_from = self.request.query_params.get('from')
        date_to = self.request.query_params.get('to')
        if tx_status:
            qs = qs.filter(status=tx_status)
        if date_from:
            qs = qs.filter(created_at__gte=date_from)
        if date_to:
            qs = qs.filter(created_at__lte=date_to)
        return qs


class TimeBankSummaryView(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    GET /api/timebank/summary/?period=month
    Returns stats for the dashboard.
    """
    serializer_class = TimeTransactionSerializer  # placeholder, we override list

    def list(self, request, *args, **kwargs):
        wallet = _get_or_create_wallet(request.user)
        period = request.query_params.get('period', 'month')

        now = timezone.now()
        if period == 'month':
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        elif period == 'week':
            start = (now - timezone.timedelta(days=now.weekday())).replace(
                hour=0, minute=0, second=0, microsecond=0
            )
        else:
            start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)

        txs = TimeTransaction.objects.filter(
            wallet=wallet, status='posted', created_at__gte=start,
        )
        earned = txs.filter(direction='credit').aggregate(
            total=Sum('minutes'),
        )['total'] or 0
        spent = txs.filter(direction='debit').aggregate(
            total=Sum('minutes'),
        )['total'] or 0

        completed_exchanges = ServiceExchange.objects.filter(
            Q(provider=request.user) | Q(receiver=request.user),
            completion_state='approved',
            ended_at__gte=start,
        ).count()

        total_exchanges = ServiceExchange.objects.filter(
            Q(provider=request.user) | Q(receiver=request.user),
        ).exclude(completion_state='pending_confirmation').count()

        disputed = ServiceExchange.objects.filter(
            Q(provider=request.user) | Q(receiver=request.user),
            completion_state='disputed',
        ).count()

        reliability = (
            round((completed_exchanges / total_exchanges) * 100, 1)
            if total_exchanges > 0 else 100.0
        )

        return Response({
            'period': period,
            'period_start': start.isoformat(),
            'balance_minutes': wallet.balance_minutes,
            'pending_minutes': wallet.pending_minutes,
            'lifetime_earned_minutes': wallet.lifetime_earned_minutes,
            'lifetime_spent_minutes': wallet.lifetime_spent_minutes,
            'period_earned_minutes': earned,
            'period_spent_minutes': spent,
            'period_net_minutes': earned - spent,
            'completed_exchanges': completed_exchanges,
            'disputed_exchanges': disputed,
            'reliability_pct': reliability,
        })


class TransferView(viewsets.ViewSet):
    """
    POST /api/timebank/transfer/
    Peer-to-peer time gift.
    """

    def create(self, request):
        from django.contrib.auth import get_user_model
        User = get_user_model()

        serializer = TransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        recipient_id = serializer.validated_data['recipient_id']
        minutes = serializer.validated_data['minutes']

        try:
            recipient = User.objects.get(pk=recipient_id)
        except User.DoesNotExist:
            return Response(
                {'detail': 'Recipient not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        if recipient == request.user:
            return Response(
                {'detail': 'Cannot transfer to yourself.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        sender_wallet = _get_or_create_wallet(request.user)
        if sender_wallet.balance_minutes < minutes:
            return Response(
                {'detail': 'Insufficient balance.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        recipient_wallet = _get_or_create_wallet(recipient)

        with db_transaction.atomic():
            TimeTransaction.objects.create(
                wallet=sender_wallet,
                direction='debit',
                minutes=minutes,
                status='posted',
                reason='transfer',
                note=f'Transfer to {recipient.username}',
                created_by=request.user,
            )
            sender_wallet.balance_minutes -= minutes
            sender_wallet.lifetime_spent_minutes += minutes
            sender_wallet.save(update_fields=[
                'balance_minutes', 'lifetime_spent_minutes', 'updated_at',
            ])

            TimeTransaction.objects.create(
                wallet=recipient_wallet,
                direction='credit',
                minutes=minutes,
                status='posted',
                reason='transfer',
                note=f'Transfer from {request.user.username}',
                created_by=request.user,
            )
            recipient_wallet.balance_minutes += minutes
            recipient_wallet.lifetime_earned_minutes += minutes
            recipient_wallet.save(update_fields=[
                'balance_minutes', 'lifetime_earned_minutes', 'updated_at',
            ])

        return Response({
            'detail': f'Transferred {minutes} minutes to {recipient.username}.',
            'sender_balance': sender_wallet.balance_minutes,
        })
