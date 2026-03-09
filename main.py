# main.py — versión actualizada para youtube-transcript-api >= 0.6

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from youtube_transcript_api import YouTubeTranscriptApi
import uvicorn, os

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/transcript")
def get_transcript(video_id: str):
    try:
        ytt = YouTubeTranscriptApi()
        langs = ["es", "es-419", "es-AR", "en"]

        # Intentar con idiomas preferidos primero
        try:
            fetched = ytt.fetch(video_id, languages=langs)
        except Exception:
            # Si falla, buscar cualquier transcripción disponible
            transcript_list = ytt.list(video_id)
            transcript = next(iter(transcript_list))
            fetched = transcript.fetch()

        text = " ".join(s.text for s in fetched)
        return JSONResponse(
            content={"ok": True, "transcript": text},
            headers={"Access-Control-Allow-Origin": "*"}
        )
    except Exception as e:
        return JSONResponse(
            content={"ok": False, "error": str(e)},
            headers={"Access-Control-Allow-Origin": "*"}
        )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
