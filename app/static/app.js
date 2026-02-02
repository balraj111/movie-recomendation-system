const btn = document.getElementById('btn');
const input = document.getElementById('query');
const results = document.getElementById('results');
const status = document.getElementById('status');

async function recommend() {
  const q = input.value.trim();
  results.innerHTML = '';
  status.textContent = '';

  if (!q) {
    status.textContent = 'Please enter a keyword.';
    return;
  }

  status.textContent = 'Loading...';

  try {
    const res = await fetch(`/api/recommend?query=${encodeURIComponent(q)}`);
    const data = await res.json();

    if (data.error) {
      status.textContent = data.error;
      return;
    }

    status.textContent = '';

    if (!data.results || data.results.length === 0) {
      status.textContent = 'No results found.';
      return;
    }

    for (const movie of data.results) {
      const li = document.createElement('li');
      li.className = 'card';

      const poster = movie.poster && movie.poster !== 'N/A'
        ? `<img src="${movie.poster}" alt="${movie.title}" />`
        : '<div class="poster placeholder">No Image</div>';

      li.innerHTML = `
        ${poster}
        <div class="meta">
          <h3>${movie.title}</h3>
          <p>${movie.year}</p>
          <p class="imdb">${movie.imdb_id}</p>
        </div>
      `;

      results.appendChild(li);
    }
  } catch (err) {
    status.textContent = 'Something went wrong. Please try again.';
  }
}

btn.addEventListener('click', recommend);
input.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') recommend();
});
