from django.shortcuts import render, redirect
from django.views.decorators.csrf import ensure_csrf_cookie
from chat.models import Room, Message
from django.utils.html import strip_tags
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
import logging

logger = logging.getLogger(__name__)


@ensure_csrf_cookie
def home(request):
    return render(request, "home.html")


def room(request, room_name):
    username = strip_tags(request.GET.get("username"))
    try:
        room_details = Room.objects.get(name=room_name)
        if not username:
            return redirect("/")
        return render(
            request,
            "room.html",
            {"room_details": room_details, "username": username},
        )
    except Room.DoesNotExist:
        return redirect("/")


def checkview(request):
    room_name = strip_tags(request.POST["room_name"])
    username = strip_tags(request.POST["username"])

    if not Room.objects.filter(name=room_name).exists():
        new_room = Room.objects.create(name=room_name)
        new_room.save()
    return redirect(f"/{room_name}/?username={username}")


@require_POST
def send(request):
    message = strip_tags(request.POST["message"])
    username = strip_tags(request.POST["username"])
    room_id = request.POST["room_id"]

    if message:
        message = strip_tags(message)
    if username:
        username = strip_tags(username)
    if room_id:
        try:
            room_id = int(room_id)
            room_exists = Room.objects.filter(id=room_id).exists()
            if not room_exists:
                logger.error(f"Room with id {room_id} does not exist.")
                return JsonResponse({"error": "Room does not exist"}, status=404)
        except (TypeError, ValueError) as e:
            logger.error(f"Error processing room_id: {e}", exc_info=True)
            return JsonResponse({"error": "Invalid room_id"}, status=400)

    if not message or not username or not room_id:
        return JsonResponse({"error": "Missing required fields"}, status=400)

    try:
        new_message = Message.objects.create(
            value=message, user_name=username, room_id=room_id
        )
        new_message.save()
        return JsonResponse({"message": "Message sent successfully"}, status=200)
    except Exception as e:
        logger.error(f"Error creating message: {e}", exc_info=True)
        return JsonResponse({"error": "Failed to send message"}, status=500)


def get_messages(request, room_name):
    logger.info(f"Fetching messages for room: {room_name}")
    try:
        room_details = Room.objects.get(name=room_name)

        messages = Message.objects.filter(room=room_details).order_by("date")
        formattedMessages = [
            {
                "value": message.value,
                "username": message.user_name,
                "dateTime": message.date.isoformat(),
            }
            for message in messages
        ]
        logger.info(f"Retrieved messages: {formattedMessages}")
        return JsonResponse({"messages": formattedMessages})
    except Room.DoesNotExist:
        return JsonResponse({"error": "Room does not exist"}, status=404)


# Just suppress annoying favicon errors in logs.
def favicon(request):
    return HttpResponse(status=204)
