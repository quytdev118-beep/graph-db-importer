from fastapi import APIRouter, Depends, HTTPException, status
from app.services.importer import GraphBatchImporter
from app.api.deps import get_importer_use_case
from app.schemas.import_results import ImportResponse

router = APIRouter()

@router.post(
    "/imports",
    response_model=ImportResponse,
    status_code=status.HTTP_200_OK,
    summary="Trigger batch folder import",
    description="Reads all files from the configured folder and imports them into Neo4j."
)
async def trigger_import(
        importer: GraphBatchImporter = Depends(get_importer_use_case)
):
    """
    Trigger the graph import process from the configured source folder.
    Returns the list of successfully imported files and any errors encountered.
    """
    import_results = importer.execute_folder_import()

    if import_results["failed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Some files failed to import.",
                "details": import_results["failed"]
            }
        )

    return {
        "status": "success",
        "imported": import_results["success"],
        "failed": []
    }
