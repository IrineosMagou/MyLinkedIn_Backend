# ====================================================================================
#ADS
# =====================================================================================
from fastapi import  APIRouter,  Depends, Response
from app.validation.token_val import *
from app.services.not_restructured_yet.ads_service import AdsService
from app.schemas.ads_schemas import *

router = APIRouter(prefix="/ads", tags=["AdsService"])
CurrentUser = Annotated[str, Depends(get_current_user)]


# UPLOAD_AD
@router.post("/upload_ad", status_code = 201)
async def upload_ad(current_user :CurrentUser, ad: UploadAd,  conn=Depends(establish_conn)):
    ads = AdsService(conn)
    upload = ads.upload_ads(current_user['user'], ad)
    return {'Message': upload}

@router.get("/grid", status_code = 200)
async def view_ads(current_user: CurrentUser, response :Response, conn = Depends(establish_conn)):
    art = AdsService(conn)
    ads = art.user_ads(current_user['user'])
    if not ads:
        response.status_code = status.HTTP_404_NOT_FOUND
    return {"data": ads }

@router.get("/full_ad/{ad_id}", status_code = 200)
async def full_ad(_:  CurrentUser, ad_id: int, conn = Depends(establish_conn)):
    full = AdsService(conn)
    ad = full.full_ad(ad_id)
    return {"data": ad }


@router.get("/get_my_ads")
async def my_ads(current_user: CurrentUser, conn = Depends(establish_conn)):
    ad = AdsService(conn)
    titles = ad.my_ads(current_user['user'])
    if not titles:
        return {"Message": " No uploaded articles to show"}
    return {"data": titles}

# AD_INTEREST  
@router.post("/ad_interest", status_code = 201)
async def ad_interest(current_user: CurrentUser, ad: InterestAd, conn = Depends(establish_conn)):
    interest = AdsService(conn)
    int = interest.ad_interest(current_user['user'], ad.id, ad.interest)
    return {"data": int}

# AD_COMMENT  
@router.post("/comment_ad", status_code = 201)
async def ad_com(current_user: CurrentUser, comment: CommentAd, conn = Depends(establish_conn)):
    com = AdsService(conn)
    msg = com.ad_comment(current_user['user'], comment.ad_id, comment.comment)
    return{"Message": msg}
