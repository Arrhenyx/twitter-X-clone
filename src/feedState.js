export function createLocalPost(content, id) {
  return {
    id,
    name: 'Fatemeh Faraji',
    handle: 'fatemeh',
    initials: 'FF',
    avatarTone: 'rose',
    verified: false,
    following: true,
    content,
    createdAt: 'now',
    comments: 0,
    reposts: 0,
    likes: 0,
    views: 1,
    liked: false,
    reposted: false,
    bookmarked: false,
    replies: [],
  };
}

export function togglePostFlag(posts, id, flag, countKey) {
  return posts.map((post) => {
    if (post.id !== id) return post;
    const enabled = !post[flag];
    const updated = { ...post, [flag]: enabled };
    if (countKey) updated[countKey] = Math.max(0, (Number(post[countKey]) || 0) + (enabled ? 1 : -1));
    return updated;
  });
}

export function replyToPost(posts, id, text, replyId = `reply-${Date.now()}`) {
  const replyText = String(text).trim();
  if (!replyText) return posts;
  return posts.map((post) => post.id === id
    ? { ...post, comments: post.comments + 1, replies: [...(post.replies || []), { id: replyId, text: replyText }] }
    : post);
}

export function filterFeed(posts, { activeNav = 'Home', feedTab = 'For you', searchQuery = '' } = {}) {
  let results = posts;
  if (activeNav === 'Bookmarks') results = results.filter((post) => post.bookmarked);
  if (feedTab === 'Following' && activeNav === 'Home') results = results.filter((post) => post.following || post.handle === 'fatemeh');
  if (searchQuery) {
    const query = searchQuery.toLowerCase().replace(/^#/, '');
    results = results.filter((post) => `${post.name} ${post.handle} ${post.content}`.toLowerCase().includes(query));
  }
  return results;
}
