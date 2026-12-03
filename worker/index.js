// Starts the readme workflow every hour. Secret: GH_TOKEN (fine-grained PAT, this repo only, Actions: read & write).
const URL = 'https://api.github.com/repos/1unarzDev/1unarzDev/actions/workflows/readme.yml/dispatches';

export default {
  async scheduled(_event, env) {
    const r = await fetch(URL, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${env.GH_TOKEN}`,
        Accept: 'application/vnd.github+json',
        'User-Agent': 'readme-tick',
      },
      body: JSON.stringify({ ref: 'main' }),
    });
    if (r.status !== 204) throw new Error(`dispatch failed: ${r.status} ${await r.text()}`);
  },
};
