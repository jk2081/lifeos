// A missing email or phone (issue 178): whether what the owner typed looks like one. The server checks again before anything is saved.
export function addressValid(channel, value) {
  const v = (value || '').trim()
  if (channel === 'whatsapp') {
    const digits = v.replace(/\D/g, '')
    return /^\+?[\d\s().-]+$/.test(v) && digits.length >= 8 && digits.length <= 15
  }
  return /^[^\s@<>()]+@[^\s@<>()]+\.[^\s@<>()]{2,}$/.test(v)
}
