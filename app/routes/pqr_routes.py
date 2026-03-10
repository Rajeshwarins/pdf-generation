# from fastapi import APIRouter
# from fastapi.responses import Response
# from app.services.pqr_service import get_pqr_data
# from app.services.pdf_service import generate_pdf_from_payload

# router = APIRouter()


# @router.get("/pqr/{pqr_id}")
# async def fetch_pqr(pqr_id: int):
#     data = await get_pqr_data(pqr_id)
#     pdf_bytes = await generate_pdf_from_payload(data)

#     return Response(
#         content=pdf_bytes,
#         media_type="application/pdf",
#         headers={
#             "Content-Disposition": f"attachment; filename=pqr_{pqr_id}.pdf"
#         },
#     )


# from fastapi import APIRouter, Request
# from app.services.pqr_service import get_pqr_data

# router = APIRouter()

# @router.get("/pqr/{pqr_id}")
# async def fetch_pqr(pqr_id: int, request: Request):
#     auth_header = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6Im1hbmlzaGEuY2hvdWRodXJ5QHpvbmdvdml0YS5jb20iLCJpZCI6OSwiZXhwIjoxNzcyNzk1MjExLCJ0b2tlbl90eXBlIjoiYWNjZXNzIn0.iqfXnbahLKnGRYRhEGOR6Mrf4KhvmadJ7YprEOJWs3Y"

#     data = await get_pqr_data(pqr_id, auth_header)

#     return data



from fastapi import APIRouter, HTTPException, Response
from fastapi.concurrency import run_in_threadpool
from app.services.pdf_service import generate_pdf_from_payload
from app.services.pqr_service import get_pqr_data
from app.services.minio_service import get_header_logo_base64

router = APIRouter()

@router.get("/pqr/{pqr_id}")
async def fetch_pqr(pqr_id: int):
    auth_header = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6Im1hbmlzaGEuY2hvdWRodXJ5QHpvbmdvdml0YS5jb20iLCJpZCI6OSwiZXhwIjoxNzczMjA0NjQ1LCJ0b2tlbl90eXBlIjoiYWNjZXNzIn0.wyyumJlDe5OS1P92VTKe5qY-TEwuktv_aeyXQtS7axg"

    data = await get_pqr_data(pqr_id, auth_header)

    if "template_header" in data:
        for row in data["template_header"].get("rows", []):
            for cell in row.get("cells", []):
                if cell.get("cell_type") == "image":
                    img_str = await run_in_threadpool(get_header_logo_base64)
                    
                    if img_str:
                        cell["image"]["signed_url"] = img_str
                        print(f"--- Successfully injected bucket image (Length: {len(img_str)}) ---")

    try:
        print("--- STARTING PDF RENDER ---")
        pdf_bytes = await generate_pdf_from_payload(data)
        print("--- PDF RENDER COMPLETE ---")
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=pqr_{pqr_id}.pdf"
            },
        )
    except Exception as e:
        print(f"--- PDF GEN FAILED: {str(e)} ---")
        raise HTTPException(status_code=500, detail="Error generating PDF")

# from fastapi import APIRouter, HTTPException, Response
# from fastapi.concurrency import run_in_threadpool
# import json
# import os

# # Import your services
# from app.services.pdf_service import generate_pdf_from_payload
# from app.services.minio_service import get_header_logo_base64

# router = APIRouter()

# @router.get("/generate")
# async def generate_pdf():
#     # 1. Define paths correctly
#     base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#     json_path = os.path.join(base_dir, "data", "sample.json")

#     # 2. Load the JSON payload
#     try:
#         with open(json_path, "r") as f:
#             payload = json.load(f)
#     except FileNotFoundError:
#         raise HTTPException(status_code=404, detail=f"JSON not found at {json_path}")

#     # 3. Process the Header Images
#     if "template_header" in payload:
#         for row in payload["template_header"].get("rows", []):
#             for cell in row.get("cells", []):
#                 if cell.get("cell_type") == "image":
#                     # We no longer pass 'filename'. 
#                     # The function now fetches directly from the bucket.
#                     img_base64 = await run_in_threadpool(get_header_logo_base64)
                    
#                     if img_base64:
#                         cell["image"]["signed_url"] = img_base64
#                         # Print length instead of the whole string to keep logs clean
#                         print(f"--- Injected Base64 (Length: {len(img_base64)}) ---")

#     # 4. Generate PDF
#     try:
#         pdf_bytes = await generate_pdf_from_payload(payload)
        
#         return Response(
#             content=pdf_bytes,
#             media_type="application/pdf",
#             headers={
#                 "Content-Disposition": f"attachment; filename=pqr_{payload.get('id', 'report')}.pdf"
#             }
#         )
#     except Exception as e:
#         print(f"PDF Generation Error: {e}")
#         raise HTTPException(status_code=500, detail="Failed to create PDF")