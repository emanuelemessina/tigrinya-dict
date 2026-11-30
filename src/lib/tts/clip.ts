/** Clip file name: first 16 hex digits of SHA-256(text), as clip_name() in tools/export_tts.py. */
export async function clipName(text: string): Promise<string> {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return Array.from(new Uint8Array(digest).slice(0, 8), (b) => b.toString(16).padStart(2, '0')).join('');
}
