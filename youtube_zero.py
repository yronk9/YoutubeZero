"""YouTube Zero: double-click to run."""
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8000  # keep this fixed so saved video times persist

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>YouTube Zero</title>
<style>
  body, html { margin: 0; padding: 0; width: 100%; height: 100%; overflow-x: hidden; scroll-behavior: smooth; }
  body { -ms-overflow-style: none; scrollbar-width: none; }
  body::-webkit-scrollbar { display: none; }
  .input-container { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); text-align: center; }
  #video-link { width: 300px; padding: 10px; margin-bottom: 10px; }
  #submit-link { padding: 10px 20px; }
  .scrollable-content { height: 200vh; }
  .iframe-container { width: 100%; height: 100vh; overflow: hidden; display: none; }
  .iframe-container iframe { width: 100%; height: 100%; border: none; }
  .comments-section { position: fixed; bottom: 0; left: 50%; transform: translateX(-50%) translateY(100%); width: 80%; max-width: 800px; height: 70vh; background: rgba(241,241,241,0.9); border-radius: 20px 20px 0 0; padding: 20px; box-sizing: border-box; transition: transform 0.5s ease; overflow-y: auto; z-index: 1000; }
  .comments-section.visible { transform: translateX(-50%) translateY(0); }
  .comment { background: white; border-radius: 10px; padding: 10px; margin-bottom: 10px; }
  .comment-author { font-weight: bold; }
  .comment-text { margin-top: 5px; }
</style>
</head>
<body>
<div class="input-container" id="input-section">
  <input type="text" id="video-link" placeholder="Enter YouTube video link">
  <button id="submit-link">Load Video</button>
</div>
<div class="scrollable-content">
  <div class="iframe-container" id="video-section"><div id="youtube-video"></div></div>
</div>
<div class="comments-section" id="comments">
  <h2>Comments</h2>
  <div id="comments-container"></div>
</div>
<script src="https://www.youtube.com/iframe_api"></script>
<script>
  const $ = id => document.getElementById(id);

  $('submit-link').addEventListener('click', () => {
    const match = $('video-link').value.match(/(?:youtu\.be\/|embed\/|shorts\/|[?&]v=)([\w-]{11})/);
    if (!match) return alert('Invalid YouTube link. Please try again.');
    if (!window.YT || !YT.Player) return alert('YouTube is still loading. Try again in a moment.');

    $('input-section').style.display = 'none';
    $('video-section').style.display = 'block';
    new YT.Player('youtube-video', {
      height: '100%',
      width: '100%',
      videoId: match[1],
      playerVars: { origin: location.origin },
      events: { onReady: e => onPlayerReady(e.target, match[1]) }
    });
  });

  function onPlayerReady(player, videoId) {
    const key = 'videoTime:' + videoId;
    const saved = localStorage.getItem(key);
    if (saved) player.seekTo(parseFloat(saved));
    setInterval(() => localStorage.setItem(key, player.getCurrentTime()), 1000);
    showComments();
  }

  function showComments() {
    // Placeholder comments, not real YouTube ones
    [["User1", "Great video!"], ["User2", "I love this game!"], ["User3", "xQc is hilarious!"],
     ["User4", "Can't wait for the full release!"], ["User5", "Silent Hill 2 is a classic!"]]
      .forEach(([author, text]) => {
        $('comments-container').insertAdjacentHTML('beforeend',
          `<div class="comment"><div class="comment-author">${author}</div><div class="comment-text">${text}</div></div>`);
      });
  }

  window.addEventListener('scroll', () => {
    $('comments').classList.toggle('visible', window.scrollY > window.innerHeight * 0.2);
  });
</script>
</body>
</html>"""


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        body = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


try:
    with ThreadingHTTPServer(("127.0.0.1", PORT), Page) as server:
        url = f"http://localhost:{PORT}/"
        print(f"Running at {url}\nClose this window to stop.")
        webbrowser.open(url)
        server.serve_forever()
except Exception as error:
    print(f"Couldn't start: {error}")
    input("Press Enter to close.")
