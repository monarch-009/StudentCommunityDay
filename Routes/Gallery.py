from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from Database.mongo import db
from bson import ObjectId
from Utils.GoogleDrive import list_images_in_folder
from datetime import datetime
import pytz

gallery_bp = Blueprint('gallery', __name__, url_prefix='/gallery')

folder_id = '1SsMHV2DmVLtoH516BPdsqkft5ltGaeCW'

def get_current_time():
    tz = pytz.timezone('Asia/Kolkata')
    return datetime.now(tz)

@gallery_bp.route('/')
def gallery():
    image_urls = list_images_in_folder(folder_id)

    for url in image_urls:
        if db.gallery_posts.find_one({"image_url": url}) is None:
            db.gallery_posts.insert_one({
                "image_url": url,
                "likes": [],
                "comments": []
            })

    posts = list(db.gallery_posts.find().sort("_id", -1))
    
    # Convert ObjectId to string for JSON serialization
    posts_serialized = []
    for post in posts:
        post['_id'] = str(post['_id'])
        posts_serialized.append(post)

    return render_template('gallery/index.html',
                           posts=posts_serialized,
                           user=current_user)