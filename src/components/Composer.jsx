import { CalendarDays, Image, ListFilter, MapPin, Smile } from 'lucide-react';
import { useState } from 'react';
import Avatar from './Avatar';

export default function Composer({ onPublish, composerRef, user }) {
  const [draft, setDraft] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const maxLength = 280;

  async function submit(event) {
    event.preventDefault();
    const text = draft.trim();
    if (!text || submitting) return;
    setSubmitting(true);
    try {
      const published = await onPublish(text);
      if (published !== false) setDraft('');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form ref={composerRef} className="composer" onSubmit={submit}>
      <Avatar initials={user?.initials || 'U'} tone="sky" size="md" />
      <div className="composer-main">
        <div className="composer-audience"><span>Everyone can reply</span><span className="audience-chevron">⌄</span></div>
        <label className="sr-only" htmlFor="post-draft">What’s happening?</label>
        <textarea id="post-draft" value={draft} onChange={(event) => setDraft(event.target.value.slice(0, maxLength))} placeholder="What’s happening?" rows={2} maxLength={maxLength} />
        <div className="composer-footer">
          <div className="composer-tools" aria-label="Post options">
            <button type="button" title="Add image (not available yet)" aria-label="Add image"><Image size={18} /></button>
            <button type="button" title="Add a poll (not available yet)" aria-label="Add a poll"><ListFilter size={18} /></button>
            <button type="button" title="Add emoji (not available yet)" aria-label="Add emoji"><Smile size={18} /></button>
            <button type="button" title="Schedule (not available yet)" aria-label="Schedule"><CalendarDays size={18} /></button>
            <button type="button" title="Add location (not available yet)" aria-label="Add location"><MapPin size={18} /></button>
          </div>
          <div className="composer-publish">
            {draft.length > 210 && <span className="character-count">{maxLength - draft.length}</span>}
            {draft.length > 0 && <span className="composer-divider" />}
            <button className="primary-button composer-submit" type="submit" disabled={!draft.trim() || submitting}>{submitting ? 'Posting…' : 'Post'}</button>
          </div>
        </div>
      </div>
    </form>
  );
}
