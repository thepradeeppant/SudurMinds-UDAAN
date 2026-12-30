from ..impact_reporting import report
from ..report_exports import export
from ..security import private
from . import api
from .impact_reports import scope


@api.post("/reports/export")
@private
def download_report():
    cid, data = scope()
    return export(cid, report(data))
