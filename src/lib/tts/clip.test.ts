import { expect, it } from 'vitest';
import { clipName } from './clip';

it('names clips like clip_name() in tools/export_tts.py', async () => {
  expect(await clipName('ሰላም')).toBe('87fab216a3e0240c');
  expect(await clipName('ትግርኛ')).toBe('52f154a5cd028bfd');
});
