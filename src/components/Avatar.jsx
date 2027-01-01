const tones = ['lavender', 'peach', 'mint', 'sky', 'butter', 'rose'];

export default function Avatar({ initials, tone = 'sky', size = 'md', className = '' }) {
  const safeTone = tones.includes(tone) ? tone : 'sky';
  return (
    <span className={`avatar avatar--${safeTone} avatar--${size} ${className}`} aria-hidden="true">
      {initials}
    </span>
  );
}
