document.getElementById('depart_search').addEventListener('input', async function () {
  const query = this.value;
  if (query.length < 2) return;

  const res = await fetch(`/api/airports?query=${encodeURIComponent(query)}`);
  const airports = await res.json();

  const list = document.getElementById('depart_suggestions');
  list.innerHTML = '';

  airports.forEach(airport => {
    const li = document.createElement('li');
    li.textContent = `${airport.name} (${airport.iata})`;
    li.addEventListener('click', () => {
      document.getElementById('depart_search').value = airport.name;
      document.getElementById('depart').value = airport.iata;
      list.innerHTML = '';
    });
    list.appendChild(li);
  });
});
document.getElementById('destination_search').addEventListener('input', async function () {
  const query = this.value;
  if (query.length < 2) return;

  const res = await fetch(`/api/airports?query=${encodeURIComponent(query)}`);
  const airports = await res.json();

  const list = document.getElementById('destination_suggestions');
  list.innerHTML = '';

  airports.forEach(airport => {
    const li = document.createElement('li');
    li.textContent = `${airport.name} (${airport.iata})`;
    li.addEventListener('click', () => {
      document.getElementById('destination_search').value = airport.name;
      document.getElementById('destination').value = airport.iata;
      list.innerHTML = '';
    });
    list.appendChild(li);
  });
});