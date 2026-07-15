from celery import Celery

# Instantiate Celery
celery_app = Celery("CampusHireTasks")

def init_celery(app):
    # Configure Celery using Flask config variables
    celery_app.conf.update(
        broker_url=app.config.get('CELERY_BROKER_URL'),
        result_backend=app.config.get('CELERY_RESULT_BACKEND'),
        timezone='Asia/Kolkata',
        task_track_started=True,
        imports=['tasks']
    )

    
    # Override task execution to run within the Flask app context
    class FlaskTask(celery_app.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
                
    celery_app.Task = FlaskTask
    return celery_app
