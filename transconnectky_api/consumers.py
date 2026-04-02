import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if self.user.is_anonymous:
            await self.close()
        else:
            self.group_name = f"user_{self.user.id}"
            # Join a unique group for this specific user
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # This method is called when we send a message to the group
    async def send_notification(self, event):
        await self.send(text_data=json.dumps(event["content"]))


class MeadowConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for The Meadow.
    Handles:
      - User presence in the meadow (butterflies)
      - Which flower a user is currently viewing
      - Real-time flower chat messages
    """

    # Class-level dict tracking connected users: {channel_name: user_info}
    meadow_users = {}
    # Which flower each user is viewing: {user_id: flower_id}
    flower_viewers = {}

    async def connect(self):
        self.user = self.scope["user"]
        if self.user.is_anonymous:
            await self.close()
            return

        self.meadow_group = "meadow_main"
        self.current_flower_group = None

        await self.channel_layer.group_add(self.meadow_group, self.channel_name)
        await self.accept()

        # Register presence
        user_info = await self._get_user_info()
        MeadowConsumer.meadow_users[self.channel_name] = user_info

        # Broadcast updated presence to all meadow users
        await self.channel_layer.group_send(self.meadow_group, {
            "type": "meadow.presence_update",
            "users": list(MeadowConsumer.meadow_users.values()),
        })

    async def disconnect(self, close_code):
        # Remove from flower viewer group
        if self.current_flower_group:
            await self.channel_layer.group_discard(self.current_flower_group, self.channel_name)
            MeadowConsumer.flower_viewers.pop(self.user.id, None)

        # Remove from meadow presence
        MeadowConsumer.meadow_users.pop(self.channel_name, None)
        await self.channel_layer.group_discard(self.meadow_group, self.channel_name)

        # Broadcast updated presence
        await self.channel_layer.group_send(self.meadow_group, {
            "type": "meadow.presence_update",
            "users": list(MeadowConsumer.meadow_users.values()),
        })

    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get("action")

        if action == "open_flower":
            flower_id = data.get("flower_id")
            await self._join_flower(flower_id)

        elif action == "close_flower":
            await self._leave_flower()

        elif action == "flower_message":
            flower_id = data.get("flower_id")
            content = data.get("content", "")
            if flower_id and content:
                comment = await self._save_flower_comment(flower_id, content)
                # Broadcast to everyone viewing this flower
                flower_group = f"meadow_flower_{flower_id}"
                user_info = await self._get_user_info()
                await self.channel_layer.group_send(flower_group, {
                    "type": "meadow.flower_chat",
                    "message": {
                        "id": comment.id,
                        "user_id": self.user.id,
                        "username": user_info["username"],
                        "profile_pic": user_info["profile_pic"],
                        "content": content,
                        "created_at": comment.created_at.isoformat(),
                    },
                })

    async def _join_flower(self, flower_id):
        """User opens a flower chat."""
        # Leave previous flower if any
        await self._leave_flower()

        self.current_flower_group = f"meadow_flower_{flower_id}"
        await self.channel_layer.group_add(self.current_flower_group, self.channel_name)
        MeadowConsumer.flower_viewers[self.user.id] = flower_id

        # Broadcast viewer list update to this flower's group
        await self._broadcast_flower_viewers(flower_id)

    async def _leave_flower(self):
        """User closes a flower chat."""
        if self.current_flower_group:
            old_flower_id = MeadowConsumer.flower_viewers.pop(self.user.id, None)
            await self.channel_layer.group_discard(self.current_flower_group, self.channel_name)
            self.current_flower_group = None
            if old_flower_id:
                await self._broadcast_flower_viewers(old_flower_id)

    async def _broadcast_flower_viewers(self, flower_id):
        """Send the current viewer list for a flower to everyone viewing it."""
        viewers = []
        for uid, fid in MeadowConsumer.flower_viewers.items():
            if fid == flower_id:
                info = await self._get_user_info_by_id(uid)
                if info:
                    viewers.append(info)

        flower_group = f"meadow_flower_{flower_id}"
        await self.channel_layer.group_send(flower_group, {
            "type": "meadow.flower_viewers",
            "flower_id": flower_id,
            "viewers": viewers,
        })

    # --- Channel layer handlers ---

    async def meadow_presence_update(self, event):
        await self.send(text_data=json.dumps({
            "type": "presence_update",
            "users": event["users"],
        }))

    async def meadow_flower_chat(self, event):
        await self.send(text_data=json.dumps({
            "type": "flower_chat",
            "message": event["message"],
        }))

    async def meadow_flower_viewers(self, event):
        await self.send(text_data=json.dumps({
            "type": "flower_viewers",
            "flower_id": event["flower_id"],
            "viewers": event["viewers"],
        }))

    # --- DB helpers ---

    @database_sync_to_async
    def _get_user_info(self):
        pic = self.user.profile_pic
        return {
            "id": self.user.id,
            "username": self.user.username,
            "profile_pic": pic.url if pic else None,
        }

    @database_sync_to_async
    def _get_user_info_by_id(self, user_id):
        from .models import CustomUser
        try:
            u = CustomUser.objects.get(id=user_id)
            pic = u.profile_pic
            return {
                "id": u.id,
                "username": u.username,
                "profile_pic": pic.url if pic else None,
            }
        except CustomUser.DoesNotExist:
            return None

    @database_sync_to_async
    def _save_flower_comment(self, flower_id, content):
        from .models import MeadowFlower, MeadowFlowerComment
        from django.utils import timezone as tz
        flower = MeadowFlower.objects.get(pk=flower_id)
        comment = MeadowFlowerComment.objects.create(
            flower=flower,
            user=self.user,
            content=content,
        )
        flower.last_activity_at = tz.now()
        flower.save(update_fields=['last_activity_at'])
        return comment