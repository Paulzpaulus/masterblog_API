from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route('/api/posts', methods=['GET','POST'])
def get_posts():
    if request.method == 'GET':
        result_posts = POSTS.copy()

        # Query-Parameter auslesen
        sort_field = request.args.get('sort')
        sort_direction = request.args.get('direction', 'asc')
        if sort_field:
            if sort_field not in ['title', 'content']:
                return jsonify({"error": "Invalid sort field"}), 400
            if sort_direction not in ['asc', 'desc']:
                return jsonify({"error": "Invalid sort direction"}), 400

            result_posts.sort(
                key=lambda post: post[sort_field].lower(),
                reverse=(sort_direction == 'desc')
            )
        return jsonify(result_posts)

    elif request.method == 'POST':
        # --- POST-Logik ---
        blogentries = request.get_json()  # JSON-Daten vom Client abrufen

        # Fehlerprüfung: Pflichtfelder prüfen
        required_fields = ['title', 'content']
        is_missing = [field for field in required_fields if not blogentries or field not in blogentries]
        if is_missing:
            return jsonify({"error": f"Missing fields: {', '.join(is_missing)}"}), 400

        # Neue ID generieren (höchste vorhandene ID + 1)
        new_id = max([post['id'] for post in POSTS], default=0) + 1

        # Neuer Post
        new_post = {
            "id": new_id,
            "title": blogentries["title"],
            "content": blogentries["content"]
        }

        POSTS.append(new_post)

        # Rückgabe: neu erstellter Post, Status 201
        return jsonify(new_post), 201


@app.route("/api/posts/<id>", methods=["DELETE", "PUT"])
def handle_posts(id):
    if request.method =="DELETE":
      post_to_delete = next((post for post in POSTS if post["id"] == int(id)), None)
      if post_to_delete:
          POSTS.remove(post_to_delete)
          return jsonify({"message": f"Post with id {id} has been deleted successfully."}), 200
      else:
          return jsonify({"error": "Post not found."}), 404

    if request.method =="PUT":
      blogentries = request.get_json()
      if blogentries == None:
        return jsonify({"message": f"no blogentries found"})

      post_to_update = next((post for post in POSTS if post["id"] ==int(id)), None)

      if not post_to_update:
        return jsonify({"error": f"Post with id {id} not found"}), 404
      post_to_update["title"] = blogentries.get("title", post_to_update["title"])
      post_to_update["content"] = blogentries.get("content", post_to_update["content"])
      return jsonify(post_to_update, 200)

@app.route("/api/posts/search", methods=["GET"])
def search_blogentry():
    title_param = request.args.get("title")
    content_param = request.args.get("content")

    results = []

    for post in POSTS:
        if (title_param and title_param.lower() in post["title"].lower()) or \
           (content_param and content_param.lower() in post["content"].lower()):
            results.append(post)

    if not results:
        return jsonify({"message": "No posts found"}), 200  # immer noch 200, kein Fehler

    return jsonify(results)



if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
