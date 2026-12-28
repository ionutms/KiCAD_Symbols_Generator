"""Scope Probe Arm Composer Page.

This module adds the scope probe arm composer to the Dash app. The composer
shows a 3D-printable oscilloscope probe arm. Users can add links and booms,
change the link length, turn the joints and download the parts as STEP
files.

The composer is a web app of its own, stored in the "probe_arm_app" folder
next to the "pages" folder. This module registers the page, adds the route
that sends the files of that folder, and shows the composer in an iframe.
The 3D view runs in the browser of the visitor, so the server only sends
files.
"""

from pathlib import Path

import dash_bootstrap_components as dbc
from dash import dcc, get_app, get_relative_path, html, register_page
from flask import Response, abort, request, send_from_directory

link_name = __name__.rsplit(".", maxsplit=1)[-1].replace("_page", "").title()
module_name = __name__.rsplit(".", maxsplit=1)[-1]

register_page(
    __name__,
    name=link_name,
    path="/scope_probe_arm",
    order=99,
    exclude_from_nav=True,
)

FILES_URL = "/scope_probe_arm_app"
FILES_FOLDER = Path(__file__).resolve().parent.parent / "probe_arm_app"

# Set here because Windows can report a wrong type for JavaScript files
CONTENT_TYPES = {
    ".html": "text/html",
    ".js": "text/javascript",
    ".step": "model/step",
}


def send_composer_file(file_name: str) -> Response:
    """Send one file of the composer.

    The files are stored compressed, with ".gz" added to their name. The
    browser unpacks them.

    Args:
        file_name (str): Path of the file inside the "probe_arm_app" folder

    Returns:
        Response: The file, or a 404 error if there is no such file

    """
    content_type = CONTENT_TYPES.get(Path(file_name).suffix)
    if content_type is None:
        abort(404)

    response = send_from_directory(
        FILES_FOLDER, f"{file_name}.gz", mimetype=content_type
    )
    response.headers["Content-Encoding"] = "gzip"

    # Files requested with a version (?v=...) never change, so the browser can
    # keep them. This saves traffic on the server.
    response.headers["Cache-Control"] = (
        "public, max-age=31536000, immutable"
        if "v" in request.args
        else "no-cache"
    )
    return response


server = get_app().server
if module_name not in server.view_functions:
    server.add_url_rule(
        f"{FILES_URL}/<path:file_name>", module_name, send_composer_file
    )

layout = dbc.Container(
    [
        dbc.Row([dbc.Col([dcc.Link("Go back Home", href="/")])]),
        html.Iframe(
            src=get_relative_path(f"{FILES_URL}/index.html"),
            title="Scope Probe Arm Composer",
            # The composer sets its own height to fill the window
            style={"width": "100%", "height": "80vh", "display": "block"},
        ),
    ],
    fluid=True,
)
