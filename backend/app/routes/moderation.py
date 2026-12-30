from .. import moderation
from ..idempotency import once
from ..security import admin, private
from ..workflow_validation import assignment, authorize
from . import api


@api.get("/moderation/feedback")
@private
def feedback_queue():
    admin()
    return {"items": moderation.queue(), "turns": moderation.turns()}


@api.post("/coordinator/tasks/<key>/turn-request")
@private
def turn_request(key):
    i, w = assignment(key)
    authorize(i, w, "coordinator")
    return once(lambda: moderation.request_turn(i, w))


@api.post("/moderation/turns/<int:key>/review")
@private
def turn_review(key):
    admin()
    return once(lambda: moderation.review_turn(key))


@api.post("/moderation/feedback/<key>/review")
@private
def review_feedback(key):
    admin()
    return moderation.review(key)
