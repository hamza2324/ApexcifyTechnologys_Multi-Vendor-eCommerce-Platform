const searchInput = document.getElementById('site-search');
const suggestionsPanel = document.getElementById('search-suggestions');
if (searchInput) {
  let timeout = null;
  searchInput.addEventListener('input', () => {
    clearTimeout(timeout);
    const query = searchInput.value.trim();
    if (!query) { suggestionsPanel.style.display = 'none'; return; }
    timeout = setTimeout(() => {
      fetch(`/search/?q=${encodeURIComponent(query)}`)
        .then(res => res.json())
        .then(data => {
          suggestionsPanel.innerHTML = '';
          if (!data.results.length) {
            suggestionsPanel.style.display = 'none';
            return;
          }
          data.results.forEach(item => {
            const link = document.createElement('a');
            link.href = `/` + item.slug + '/';
            link.textContent = `${item.name} - $${item.price}`;
            suggestionsPanel.appendChild(link);
          });
          suggestionsPanel.style.display = 'block';
        });
    }, 250);
  });
  document.addEventListener('click', event => {
    if (!searchInput.contains(event.target) && !suggestionsPanel.contains(event.target)) {
      suggestionsPanel.style.display = 'none';
    }
  });
}
