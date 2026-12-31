// Don't do this: the key ends up in a file that every visitor downloads.
fetch("http://localhost:8000/v1/stores", {
  headers: { "X-API-Key": import.meta.env.VITE_API_KEY },
});
