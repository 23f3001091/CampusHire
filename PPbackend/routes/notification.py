from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity

from models import (
    db,
    User,
    Notification
)

from utils.decorators import (
    login_required
)

notification_bp = Blueprint(
    "notification",
    __name__
)

def get_logged_in_user():

    user_id = get_jwt_identity()

    return db.session.get(
        User,
        user_id
    )

#Get Notifications
@notification_bp.route("/", methods=["GET"])
@login_required
def get_notifications():

    user = get_logged_in_user()

    notifications = Notification.query.filter_by(

        user_id=user.id

    ).order_by(

        Notification.created_at.desc()

    ).all()

    data = []

    for notification in notifications:

        data.append({

            "id": notification.id,

            "title": notification.title,

            "message": notification.message,

            "type": notification.type,

            "is_read": notification.is_read,

            "created_at": notification.created_at.isoformat()

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

#Unread Count

@notification_bp.route("/count", methods=["GET"])
@login_required
def unread_count():

    user = get_logged_in_user()

    count = Notification.query.filter_by(

        user_id=user.id,

        is_read=False

    ).count()

    return jsonify({

        "success": True,

        "count": count

    }), 200

#Mark Read

@notification_bp.route(
    "/<string:notification_id>/read",
    methods=["PUT"]
)
@login_required
def mark_read(notification_id):

    user = get_logged_in_user()

    notification = Notification.query.filter_by(

        id=notification_id,

        user_id=user.id

    ).first()

    if not notification:

        return jsonify({

            "success": False,

            "message": "Notification not found."

        }), 404

    notification.is_read = True

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Notification marked as read."

    }), 200

#Mark All Read

@notification_bp.route(
    "/read-all",
    methods=["PUT"]
)
@login_required
def read_all():

    user = get_logged_in_user()

    Notification.query.filter_by(

        user_id=user.id,

        is_read=False

    ).update({

        "is_read": True

    })

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "All notifications marked as read."

    }), 200

#Delete Notification

@notification_bp.route(
    "/<string:notification_id>",
    methods=["DELETE"]
)
@login_required
def delete_notification(notification_id):

    user = get_logged_in_user()

    notification = Notification.query.filter_by(

        id=notification_id,

        user_id=user.id

    ).first()

    if not notification:

        return jsonify({

            "success": False,

            "message": "Notification not found."

        }), 404

    db.session.delete(notification)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Notification deleted."

    }), 200

