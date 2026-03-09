from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled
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
        langs = ["es", "es-419", "es-AR", "en"]
        try:
            segments = YouTubeTranscriptApi.get_transcript(video_id, languages=langs)
        except NoTranscriptFound:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            transcript = next(iter(transcript_list)).fetch()
            segments = transcript
        text = " ".join(s["text"] for s in segments)
        return JSONResponse(
            content={"ok": True, "transcript": text},
            headers={"Access-Control-Allow-Origin": "*"}
        )
    except TranscriptsDisabled:
        return JSONResponse(content={"ok": False, "error": "Subtítulos desactivados."}, headers={"Access-Control-Allow-Origin": "*"})
    except Exception as e:
        return JSONResponse(content={"ok": False, "error": str(e)}, headers={"Access-Control-Allow-Origin": "*"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
