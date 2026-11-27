from concurrent.futures import ThreadPoolExecutor
import json
import time
import matplotlib.pyplot as plt
import requests
from bs4 import BeautifulSoup

urls = [
    "https://pl.wikipedia.org/wiki/Python",
    "https://pl.wikipedia.org/wiki/JSON",
    "https://pl.wikipedia.org/wiki/Fraktal",
    "https://pl.wikipedia.org/wiki/Sztuczna_inteligencja",
    "https://pl.wikipedia.org/wiki/Polska",
]


def download_and_save(url):
  try:
    headers = {
        "User-Agent": (
            "ProjektAnalizyTekstu/1.0 (student@uczelnia.pl) Python-requests"
        )
    }
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    title = soup.title.string if soup.title else "Brak tytułu"
    content_div = soup.find(id="mw-content-text")
    text_content = content_div.get_text() if content_div else soup.get_text()

    data = {
        "url": url,
        "title": title,
        "content": text_content,
        "char_count": len(text_content),
    }

    filename = url.split("/")[-1].replace("(", "_").replace(")", "_") + ".json"
    with open(filename, "w", encoding="utf-8") as f:
      json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"Pobrano i zapisano: {filename}")
    return filename, len(text_content)
  except Exception as e:
    print(f"Błąd przy pobieraniu {url}: {e}")
    return None, 0

start_seq = time.time()
for url in urls:
  download_and_save(url)
end_seq = time.time()
print(f"Czas wykonania (sekwencyjnie): {end_seq - start_seq:.4f} s")

start_thread = time.time()
with ThreadPoolExecutor(max_workers=5) as executor:
  list(executor.map(download_and_save, urls))
end_thread = time.time()
print(f"Czas wykonania (wielowątkowo): {end_thread - start_thread:.4f} s")

keywords = ["python", "język", "dane", "system", "program", "algorytm"]
analysis_results = {}

for url in urls:
  filename = url.split("/")[-1].replace("(", "_").replace(")", "_") + ".json"
  try:
    with open(filename, "r", encoding="utf-8") as f:
      file_data = json.load(f)
      text = file_data["content"].lower()

      counts = {kw: text.name_count if hasattr(text, 'name_count') else text.count(kw.lower()) for kw in keywords}
      analysis_results[file_data["url"]] = counts
  except FileNotFoundError:
    print(f"Plik {filename} nie istnieje.")

print("\nWyniki analizy:")
titles = list(analysis_results.keys())
x = range(len(titles))
width = 0.12

plt.figure(figsize=(14, 7))

total_width = width * len(keywords)
offset = -total_width / 2 + width / 2

for i, kw in enumerate(keywords):
  values = [analysis_results[t][kw] for t in titles]
  plt.bar(
      [pos + i * width + offset for pos in x],
      values,
      width=width,
      label=kw,
  )

plt.xlabel("Strony WWW", fontsize=12)
plt.ylabel("Liczba wystąpień słowa kluczowego", fontsize=12)
plt.title("Wystąpienia słów kluczowych w plikach JSON", fontsize=14)
plt.xticks(list(x), titles, rotation=15, ha="right", fontsize=9)
plt.legend()
plt.tight_layout()
plt.show()
