from flask_jwt_extended import create_access_token

def generate_access_token(user):
    return create_access_token(
        identity=user.id,
        additional_claims={
            "role": user.role
        }
    )