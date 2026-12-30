from ..import_review import batches, decide
from ..pilot_imports import prepare
from ..security import private
from . import api


@api.get("/pilot-imports")
@private
def import_reviews():
    return batches()


@api.post("/pilot-imports/preview")
@private
def pilot_preview():
    return prepare()


@api.post("/pilot-imports/<key>/review")
@private
def pilot_review(key):
    return decide(key)


@api.post("/pilot-imports/<key>/confirm")
@private
def pilot_confirm(key):
    return prepare(key)
