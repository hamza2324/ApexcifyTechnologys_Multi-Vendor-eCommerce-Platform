function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
      cookie = cookie.trim();
      if (cookie.startsWith(name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

function addToCart(productId) {
  const quantity = document.querySelector('#add-cart-form input[name="quantity"]').value || 1;
  fetch('/cart/api/add/', {
    method: 'POST',
    headers: { 'X-CSRFToken': getCookie('csrftoken') },
    body: new URLSearchParams({ product_id: productId, quantity }),
  })
    .then(res => res.json())
    .then(data => {
      if (data.error) throw new Error(data.error);
      showToast(data.message);
      document.querySelector('.badge').textContent = data.cart_count;
    })
    .catch(error => showToast(error.message, 'error'));
}

function updateCart(productId, quantity) {
  fetch('/cart/api/update/', {
    method: 'POST',
    headers: { 'X-CSRFToken': getCookie('csrftoken') },
    body: new URLSearchParams({ product_id: productId, quantity }),
  })
    .then(res => res.json())
    .then(data => {
      if (data.error) throw new Error(data.error);
      showToast(data.message);
      document.querySelector('.badge').textContent = data.cart_count;
      location.reload();
    })
    .catch(error => showToast(error.message, 'error'));
}

function removeCart(productId) {
  fetch('/cart/api/remove/', {
    method: 'POST',
    headers: { 'X-CSRFToken': getCookie('csrftoken') },
    body: new URLSearchParams({ product_id: productId }),
  })
    .then(res => res.json())
    .then(data => {
      if (data.error) throw new Error(data.error);
      showToast(data.message);
      document.querySelector('.badge').textContent = data.cart_count;
      location.reload();
    })
    .catch(error => showToast(error.message, 'error'));
}
