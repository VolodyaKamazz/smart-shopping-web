from .models import SearchRequest

SESSION_KEY = "search_request_ids"
MAX_SESSION_SEARCHES = 50


def remember_search(session, search_id):
    ids = [value for value in session.get(SESSION_KEY, []) if value != str(search_id)]
    ids.append(str(search_id))
    session[SESSION_KEY] = ids[-MAX_SESSION_SEARCHES:]


def claim_session_searches(session, user):
    ids = session.pop(SESSION_KEY, [])
    moved = SearchRequest.objects.filter(user__isnull=True, pk__in=ids).update(user=user) if ids else 0
    key = session.session_key
    if key:
        moved += SearchRequest.objects.filter(user__isnull=True, session_key=key).update(user=user)
    return moved
