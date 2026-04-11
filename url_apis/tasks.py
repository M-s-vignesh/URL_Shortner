from celery import shared_task
from .models import ClickAnalytics, UrlShortner

@shared_task
def add_user_details(ip,
                     agent,
                     refer,
                     city,
                     country,
                     url_id):
    try:
        url = UrlShortner.objects.get(id=url_id)
        ClickAnalytics.objects.create(url=url,
                                      ip_address=ip,
                                      user_agent=agent,
                                      country=country,
                                      city=city)
        print("created...........")
    except Exception as e:
        print(f"Error Occurred : {e}")