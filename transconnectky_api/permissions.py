# myapp/permissions.py
from rest_framework import permissions


def _object_is_public(obj):
    """
    Determine if an object should be treated as public for SAFE_METHODS.
    Falls back to parent post's public if present; otherwise True.
    """
    public = getattr(obj, 'public', None)
    if public is not None:
        return bool(public)
    # Fallback: if this is a comment-like object, use the parent post's public
    post = getattr(obj, 'post', None)
    if post is not None:
        return bool(getattr(post, 'public', True))
    # Default allow reads; views should already filter visibility appropriately
    return True


class IsOwnerOrReadOnlyPublic(permissions.BasePermission):
    """
    Only allow owners to edit/delete.
    SAFE_METHODS are allowed if the object (or its parent post) is public,
    or if the requester is the owner.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return _object_is_public(obj) or (
                request.user and request.user == getattr(obj, 'user', None)
            )

        # Write permissions (PUT, PATCH, DELETE) are only allowed to the owner.
        return getattr(obj, 'user', None) == request.user


class IsOwnerOrModeratorOrReadOnlyPublic(permissions.BasePermission):
    """
    Owners can edit/delete their own objects.
    Moderators (user.is_moderator == True) can edit/delete any object.
    SAFE_METHODS are allowed if the object (or its parent post) is public,
    or if the requester is the owner.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            owner = (request.user and request.user == getattr(obj, 'user', None))
            return _object_is_public(obj) or owner

        if not (request.user and request.user.is_authenticated):
            return False

        # Allow if moderator or owner
        if getattr(request.user, 'is_moderator', False):
            return True
        return getattr(obj, 'user', None) == request.user


class IsModerator(permissions.BasePermission):
    """
    Moderator-only access (for review endpoints).
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, 'is_moderator', False)
        )
