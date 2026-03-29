from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.db import transaction as db_transaction
from django.contrib.auth import get_user_model

from ..models import Dispute, TimeTransaction, TimeWallet, ServiceExchange
from ..serializers import (
    DisputeSerializer, DisputeResolveSerializer,
    AdminAdjustSerializer, TimeTransactionSerializer,
)

User = get_user_model()


def _get_or_create_wallet(user):
    wallet, _ = TimeWallet.objects.get_or_create(user=user)
    return wallet


class AdminDisputeViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """
    Admin dispute management.

    GET  /api/admin/timebank/disputes/              — list (filter ?status=open)
    GET  /api/admin/timebank/disputes/{id}/         — detail
    POST /api/admin/timebank/disputes/{id}/resolve/ — resolve dispute
    """
    serializer_class = DisputeSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        qs = Dispute.objects.select_related(
            'exchange', 'raised_by', 'resolved_by',
        )
        dispute_status = self.request.query_params.get('status')
        if dispute_status:
            qs = qs.filter(status=dispute_status)
        return qs

    @action(detail=True, methods=['post'], url_path='resolve')
    def resolve(self, request, pk=None):
        dispute = self.get_object()

        if dispute.status in ('resolved', 'rejected'):
            return Response(
                {'detail': 'Dispute already resolved.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = DisputeResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data['status']
        resolution_note = serializer.validated_data.get('resolution_note', '')
        adjust_minutes = serializer.validated_data.get('adjust_minutes', 0)

        with db_transaction.atomic():
            dispute.status = new_status
            dispute.resolution_note = resolution_note
            dispute.resolved_by = request.user
            dispute.save(update_fields=[
                'status', 'resolution_note', 'resolved_by', 'updated_at',
            ])

            exchange = dispute.exchange

            # Optionally adjust wallets
            if adjust_minutes and adjust_minutes != 0:
                provider_wallet = _get_or_create_wallet(exchange.provider)
                receiver_wallet = _get_or_create_wallet(exchange.receiver)

                if adjust_minutes > 0:
                    # Credit provider / debit receiver
                    TimeTransaction.objects.create(
                        exchange=exchange,
                        wallet=provider_wallet,
                        direction='credit',
                        minutes=adjust_minutes,
                        status='posted',
                        reason='dispute_resolution',
                        note=resolution_note,
                        created_by=request.user,
                    )
                    provider_wallet.balance_minutes += adjust_minutes
                    provider_wallet.lifetime_earned_minutes += adjust_minutes
                    provider_wallet.save(update_fields=[
                        'balance_minutes', 'lifetime_earned_minutes', 'updated_at',
                    ])

                    TimeTransaction.objects.create(
                        exchange=exchange,
                        wallet=receiver_wallet,
                        direction='debit',
                        minutes=adjust_minutes,
                        status='posted',
                        reason='dispute_resolution',
                        note=resolution_note,
                        created_by=request.user,
                    )
                    receiver_wallet.balance_minutes -= adjust_minutes
                    receiver_wallet.lifetime_spent_minutes += adjust_minutes
                    receiver_wallet.save(update_fields=[
                        'balance_minutes', 'lifetime_spent_minutes', 'updated_at',
                    ])
                else:
                    # Reverse: credit receiver / debit provider
                    abs_mins = abs(adjust_minutes)
                    TimeTransaction.objects.create(
                        exchange=exchange,
                        wallet=receiver_wallet,
                        direction='credit',
                        minutes=abs_mins,
                        status='posted',
                        reason='dispute_resolution',
                        note=resolution_note,
                        created_by=request.user,
                    )
                    receiver_wallet.balance_minutes += abs_mins
                    receiver_wallet.lifetime_earned_minutes += abs_mins
                    receiver_wallet.save(update_fields=[
                        'balance_minutes', 'lifetime_earned_minutes', 'updated_at',
                    ])

                    TimeTransaction.objects.create(
                        exchange=exchange,
                        wallet=provider_wallet,
                        direction='debit',
                        minutes=abs_mins,
                        status='posted',
                        reason='dispute_resolution',
                        note=resolution_note,
                        created_by=request.user,
                    )
                    provider_wallet.balance_minutes -= abs_mins
                    provider_wallet.lifetime_spent_minutes += abs_mins
                    provider_wallet.save(update_fields=[
                        'balance_minutes', 'lifetime_spent_minutes', 'updated_at',
                    ])

            # If resolved, update exchange state back from disputed
            if new_status == 'resolved' and exchange.completion_state == 'disputed':
                exchange.completion_state = 'approved'
                exchange.save(update_fields=['completion_state', 'updated_at'])

        return Response(DisputeSerializer(dispute).data)


class AdminAdjustView(viewsets.ViewSet):
    """
    POST /api/admin/timebank/adjust/ — manual wallet adjustment (admin only).
    """
    permission_classes = [IsAdminUser]

    def create(self, request):
        serializer = AdminAdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = serializer.validated_data['user_id']
        minutes = serializer.validated_data['minutes']
        direction = serializer.validated_data['direction']
        reason = serializer.validated_data['reason']

        try:
            target_user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response(
                {'detail': 'User not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        wallet = _get_or_create_wallet(target_user)

        with db_transaction.atomic():
            TimeTransaction.objects.create(
                wallet=wallet,
                direction=direction,
                minutes=minutes,
                status='posted',
                reason='adjustment',
                note=reason,
                created_by=request.user,
            )
            if direction == 'credit':
                wallet.balance_minutes += minutes
                wallet.lifetime_earned_minutes += minutes
            else:
                wallet.balance_minutes -= minutes
                wallet.lifetime_spent_minutes += minutes
            wallet.save(update_fields=[
                'balance_minutes', 'lifetime_earned_minutes',
                'lifetime_spent_minutes', 'updated_at',
            ])

        return Response({
            'detail': f'{direction.title()} {minutes} minutes for {target_user.username}.',
            'new_balance': wallet.balance_minutes,
        })


class AdminAuditLogViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    GET /api/admin/timebank/audit-log/ — global ledger + adjustment history.
    """
    serializer_class = TimeTransactionSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return TimeTransaction.objects.select_related(
            'wallet__user', 'created_by', 'exchange',
        ).all()
