import os
from flask import Flask, request, jsonify
from image_search import search_news_from_image
from flask_cors import CORS

from scraper import extract_article
from detector import analyze_article

from news_verifier import (
    search_related_articles,
    calculate_source_alignment
)


app = Flask(__name__)

CORS(app)


@app.route("/")
def home():

    return jsonify({

        "message":
            "FactOrFiction Backend is Running!",

        "status":
            "success"

    })


@app.route(
    "/verify",
    methods=["POST"]
)
def verify():

    data = request.get_json()

    if not data:

        return jsonify({

            "error":
                "No data received."

        }), 400


    url = data.get(
        "url",
        ""
    ).strip()


    if not url:

        return jsonify({

            "error":
                "Please provide a news article URL."

        }), 400


    try:

        # ----------------------------
        # STEP 1
        # Extract article
        # ----------------------------

        article = extract_article(
            url
        )


        # ----------------------------
        # STEP 2
        # Search other sources
        # ----------------------------

        related_articles = (
            search_related_articles(

                article.get(
                    "title",
                    ""
                ),

                article.get(
                    "domain",
                    ""
                )

            )
        )


        # ----------------------------
        # STEP 3
        # Compare sources
        # ----------------------------

        source_verification = (
            calculate_source_alignment(

                article.get(
                    "domain",
                    ""
                ),

                related_articles

            )
        )


        # ----------------------------
        # STEP 4
        # AI/rule analysis
        # ----------------------------

        result = analyze_article(

            article,

            source_verification

        )


        # ----------------------------
        # STEP 5
        # Add source articles
        # ----------------------------

        result["related_articles"] = (
            related_articles[:5]
        )


        return jsonify(
            result
        )


    except Exception as error:

        return jsonify({

            "error":
                str(error)

        }), 500


if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True

    )