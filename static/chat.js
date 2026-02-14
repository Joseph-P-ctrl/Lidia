const chatForm = document.querySelector('#chat-form');
const chatInput = document.querySelector('#chat-input');
const chatBox = document.querySelector('#chat-box');

function appendMessage(text, role) {
  const msg = document.createElement('div');
  msg.className = `message ${role}`;
  msg.textContent = text;
  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage(message) {
  const response = await fetch('/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message }),
  });

  if (!response.ok) {
    throw new Error('No se pudo obtener respuesta del asistente.');
  }

  return response.json();
}

chatForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const message = chatInput.value.trim();
  if (!message) {
    return;
  }

  appendMessage(message, 'user');
  chatInput.value = '';
  chatInput.focus();

  try {
    const data = await sendMessage(message);
    appendMessage(data.reply, 'bot');
  } catch (error) {
    appendMessage('No pude responder en este momento. Escríbenos al WhatsApp 954 837 316.', 'bot');
  }
});
