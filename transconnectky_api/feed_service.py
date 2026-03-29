"""
Feed event fan-out logic.

Call these helpers after a Post or Comment is created to generate
FeedEvent rows for all subscribers of the relevant Group.
"""
from django.db import transaction
from django.utils import timezone

from .models import ChatSubscription, FeedEvent


def generate_post_feed_events(post):
    """Fan out a 'chat_post_created' event to all group subscribers."""
    subscriber_ids = (
        ChatSubscription.objects
        .filter(group=post.group, muted=False)
        .exclude(user=post.user)  # don't notify the author
        .values_list('user_id', flat=True)
    )
    events = [
        FeedEvent(
            user_id=uid,
            type='chat_post_created',
            group=post.group,
            post=post,
            comment=None,
            actor=post.user,
            activity_timestamp=post.pub_date or timezone.now(),
        )
        for uid in subscriber_ids
    ]
    if events:
        FeedEvent.objects.bulk_create(events, ignore_conflicts=True)


def generate_comment_feed_events(comment):
    """Fan out a 'chat_post_commented' event to all group subscribers."""
    post = comment.post
    group = post.group
    subscriber_ids = (
        ChatSubscription.objects
        .filter(group=group, muted=False)
        .exclude(user=comment.user)  # don't notify the commenter
        .values_list('user_id', flat=True)
    )
    events = [
        FeedEvent(
            user_id=uid,
            type='chat_post_commented',
            group=group,
            post=post,
            comment=comment,
            actor=comment.user,
            activity_timestamp=comment.pub_date or timezone.now(),
        )
        for uid in subscriber_ids
    ]
    if events:
        FeedEvent.objects.bulk_create(events, ignore_conflicts=True)
