# myapp/permissions.py
from rest_framework import permissions


class IsOwnerOrReadOnlyPublic(permissions.BasePermission):
    """
    Only allow owners to edit/delete.
    Read is allowed for SAFE methods:
      - If the object has 'public', use it.
      - Otherwise, allow read or if the requester is the owner.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            public = getattr(obj, 'public', True)
            return public or (request.user and request.user == getattr(obj, 'user', None))

        # Write permissions (PUT, PATCH, DELETE) are only allowed to the owner of the resource.
        return getattr(obj, 'user', None) == request.user


class IsOwnerOrModeratorOrReadOnlyPublic(permissions.BasePermission):
    """
    Owners can edit/delete their own objects.
    Moderators (user.is_moderator == True) can edit/delete any object.
    Read is allowed for SAFE methods:
      - If the object has 'public', use it.
      - Otherwise, allow read or if the requester is the owner.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            public = getattr(obj, 'public', True)
            owner = (request.user and request.user == getattr(obj, 'user', None))
            return public or owner

        if not (request.user and request.user.is_authenticated):
            return False

        # Allow if moderator or owner
        if getattr(request.user, 'is_moderator', False):
            return True
        return getattr(obj, 'user', None) == request.user
