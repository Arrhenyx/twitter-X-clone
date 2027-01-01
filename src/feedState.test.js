import assert from 'node:assert/strict';
import test from 'node:test';
import { seedPosts } from './data.js';
import { createLocalPost, filterFeed, replyToPost, togglePostFlag } from './feedState.js';

test('creating a local post initializes the author and engagement counts', () => {
  const post = createLocalPost('Hello, world!', 'new-post');
  assert.equal(post.id, 'new-post');
  assert.equal(post.content, 'Hello, world!');
  assert.equal(post.handle, 'fatemeh');
  assert.equal(post.likes, 0);
  assert.equal(post.comments, 0);
  assert.deepEqual(post.replies, []);
});

test('liking a post increments once and undoing restores the original count', () => {
  const initial = seedPosts[0];
  const liked = togglePostFlag([initial], initial.id, 'liked', 'likes')[0];
  assert.equal(liked.liked, true);
  assert.equal(liked.likes, initial.likes + 1);
  const unliked = togglePostFlag([liked], initial.id, 'liked', 'likes')[0];
  assert.equal(unliked.liked, false);
  assert.equal(unliked.likes, initial.likes);
});

test('bookmark filtering and following selection return the right posts', () => {
  const posts = [
    { ...seedPosts[0], bookmarked: true },
    { ...seedPosts[1], following: false, bookmarked: false },
    { ...seedPosts[2], bookmarked: true },
  ];
  assert.deepEqual(filterFeed(posts, { activeNav: 'Bookmarks' }).map((post) => post.id), [posts[0].id, posts[2].id]);
  assert.deepEqual(filterFeed(posts, { activeNav: 'Home', feedTab: 'Following' }).map((post) => post.id), [posts[0].id]);
});

test('hashtag search matches the local feed with or without a leading hash', () => {
  const posts = [seedPosts[1], seedPosts[2]];
  assert.deepEqual(filterFeed(posts, { searchQuery: '#design' }).map((post) => post.id), [seedPosts[2].id]);
  assert.deepEqual(filterFeed(posts, { searchQuery: 'buildinpublic' }).map((post) => post.id), [seedPosts[1].id]);
  assert.deepEqual(filterFeed(seedPosts, { searchQuery: 'Weekend plans' }).map((post) => post.id), ['theo-04']);
});

test('replying increments the comment count and preserves the reply text', () => {
  const initial = seedPosts[0];
  const replied = replyToPost([initial], initial.id, '  Nice thought.  ', 'reply-test')[0];
  assert.equal(replied.comments, initial.comments + 1);
  assert.deepEqual(replied.replies.at(-1), { id: 'reply-test', text: 'Nice thought.' });
  assert.equal(initial.replies.length, 0);
});
