import { useState } from 'react';
import {
  BarChart3,
  BadgeCheck,
  Bookmark,
  Heart,
  MessageCircle,
  MoreHorizontal,
  Repeat2,
  Share,
} from 'lucide-react';
import Avatar from './Avatar';

function compactNumber(value) {
  if (value >= 1000) return `${(value / 1000).toFixed(value >= 10000 ? 0 : 1).replace('.0', '')}K`;
  return String(value);
}

export default function PostCard({ post, onLike, onRepost, onBookmark, onReply, onShare }) {
  const [replyOpen, setReplyOpen] = useState(false);
  const [replyDraft, setReplyDraft] = useState('');
  const [replying, setReplying] = useState(false);

  async function submitReply(event) {
    event.preventDefault();
    const text = replyDraft.trim();
    if (!text || replying) return;
    setReplying(true);
    try {
      const saved = await onReply(post.id, text);
      if (saved !== false) {
        setReplyDraft('');
        setReplyOpen(false);
      }
    } finally {
      setReplying(false);
    }
  }

  return (
    <article className="post-card">
      <Avatar initials={post.initials} tone={post.avatarTone} size="md" />
      <div className="post-body">
        <div className="post-topline">
          <div className="post-author">
            <strong>{post.name}</strong>
            {post.verified && <BadgeCheck className="verified-badge" size={15} fill="currentColor" aria-label="Verified" />}
            <span>@{post.handle}</span><span className="meta-dot">·</span><time>{post.createdAt}</time>
          </div>
          <button type="button" className="post-more" aria-label={`More options for ${post.name}'s post`}><MoreHorizontal size={19} /></button>
        </div>
        <p className="post-copy">{post.displayContent ?? post.content}</p>
        {post.media && <div className="post-media" role="img" aria-label={post.media.label}><div className={`media-art media-art--${post.media.tone}`}><span>{post.media.caption}</span></div></div>}
        {post.replies?.length > 0 && (
          <div className="reply-list" aria-label="Replies">
            {post.replies.slice(-2).map((reply) => <p key={reply.id}><strong>{reply.authorName || 'You'}</strong> {reply.text}</p>)}
          </div>
        )}
        <div className="post-actions">
          <button type="button" className="post-action action-reply" onClick={() => setReplyOpen((open) => !open)} aria-label={`Reply to ${post.name}'s post`} aria-expanded={replyOpen}>
            <MessageCircle size={17} /><span>{compactNumber(post.comments)}</span>
          </button>
          <button type="button" className={`post-action action-repost ${post.reposted ? 'is-active' : ''}`} onClick={() => onRepost(post.id)} aria-label={post.reposted ? 'Undo repost' : 'Repost'} aria-pressed={post.reposted}>
            <Repeat2 size={18} /><span>{compactNumber(post.reposts)}</span>
          </button>
          <button type="button" className={`post-action action-like ${post.liked ? 'is-active' : ''}`} onClick={() => onLike(post.id)} aria-label={post.liked ? 'Unlike' : 'Like'} aria-pressed={post.liked}>
            <Heart size={17} fill={post.liked ? 'currentColor' : 'none'} /><span>{compactNumber(post.likes)}</span>
          </button>
          <span className="post-action action-views" aria-label={`${compactNumber(post.views)} views`}><BarChart3 size={17} /><span>{compactNumber(post.views)}</span></span>
          <button type="button" className={`post-action action-bookmark ${post.bookmarked ? 'is-active' : ''}`} onClick={() => onBookmark(post.id)} aria-label={post.bookmarked ? 'Remove bookmark' : 'Bookmark'} aria-pressed={post.bookmarked}>
            <Bookmark size={17} fill={post.bookmarked ? 'currentColor' : 'none'} />
          </button>
          <button type="button" className="post-action action-share" onClick={() => onShare(post)} aria-label="Share post"><Share size={17} /></button>
        </div>
        {replyOpen && (
          <form className="inline-reply" onSubmit={submitReply}>
            <Avatar initials="FF" tone="rose" size="xs" />
            <label className="sr-only" htmlFor={`reply-${post.id}`}>Write a reply</label>
            <input id={`reply-${post.id}`} value={replyDraft} onChange={(event) => setReplyDraft(event.target.value)} placeholder="Post your reply" autoFocus />
            <button type="submit" className="primary-button" disabled={!replyDraft.trim() || replying}>{replying ? 'Replying…' : 'Reply'}</button>
          </form>
        )}
      </div>
    </article>
  );
}
