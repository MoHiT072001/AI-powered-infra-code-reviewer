from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi import BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List

from parser.terraform_parser import parse_terraform_sources, TerraformResource
from scanners.static_scanners import run_static_scanners
from policy_engine.opa_engine import evaluate_policies
from graph_engine.dependency_graph import build_dependency_graph, summarize_graph_for_ai
from ai_engine.ai_client import analyze_infrastructure, analyze_cost_optimization
from api.state import scan_results_store, create_scan_id, save_scan_result, get_scan_result
from utils.files import save_upload_to_temp_dir


router = APIRouter()


class ScanRequest(BaseModel):
    terraform_code: Optional[str] = None
    scan_id: Optional[str] = None


@router.post("/upload")
async def upload_terraform(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    scan_id, file_paths = await save_upload_to_temp_dir(files)
    return {"scan_id": scan_id, "file_paths": file_paths}


@router.post("/scan")
async def run_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    if not request.terraform_code and not request.scan_id:
        raise HTTPException(status_code=400, detail="Either terraform_code or scan_id must be provided")

    scan_id = request.scan_id or create_scan_id()

    def _execute_scan():
        try:
            sources = parse_terraform_sources(terraform_code=request.terraform_code, scan_id=request.scan_id)
            static_issues = run_static_scanners(scan_id=scan_id)

            resources_for_json = [
                {
                    "resource_type": r.resource_type,
                    "name": r.name,
                    "attributes": r.attributes,
                }
                for r in sources.resources
            ]

            policy_issues = evaluate_policies(scan_id=scan_id, resources=resources_for_json)
            graph = build_dependency_graph(sources.resources)
            graph_summary = summarize_graph_for_ai(graph)

            ai_architecture_issues = analyze_infrastructure(resources=resources_for_json, graph_summary=graph_summary)
            ai_cost_issues = analyze_cost_optimization(resources=resources_for_json, graph_summary=graph_summary)

            result = {
                "scan_id": scan_id,
                "static_issues": static_issues,
                "policy_issues": policy_issues,
                "ai_architecture_issues": ai_architecture_issues,
                "ai_cost_issues": ai_cost_issues,
            }
            save_scan_result(scan_id, result)
        except Exception as exc:  # noqa: BLE001
            save_scan_result(scan_id, {"error": str(exc)})

    background_tasks.add_task(_execute_scan)
    return {"scan_id": scan_id, "status": "queued"}


@router.get("/results/{scan_id}")
async def get_results(scan_id: str):
    result = get_scan_result(scan_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Results not found for scan_id")
    return result

