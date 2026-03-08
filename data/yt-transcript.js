#!/usr/bin/env node
// YouTube Transcript Fetcher - Gratuito
const { TranscriptClient } = require('youtube-transcript-api');

const args = process.argv.slice(2);
const videoId = args[0];
const lang = args[1] || 'en';

if (!videoId) {
  console.log('Usage: node yt-transcript.js <video_id> [lang]');
  console.log('Example: node yt-transcript.js dQw4w9WgXcQ es');
  process.exit(1);
}

async function getTranscript() {
  try {
    const client = new TranscriptClient();
    await client.ready;
    
    const transcript = await client.getTranscript(videoId, { lang });
    const text = transcript.map(t => t.text).join('\n');
    console.log(text);
  } catch (e) {
    console.error('Error:', e.message);
    process.exit(1);
  }
}

getTranscript();
