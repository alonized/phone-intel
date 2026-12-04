# phone-intel

Everything a phone number tells you **without calling it or querying a paid API**.

```
$ phone-intel "+31 6 12345678"

+31 6 12345678
  valid       yes
  e164        +31612345678
  country     NL
  location    Netherlands
  type        mobile
  carrier     KPN
  timezone    Europe/Amsterdam
  formats     +31612345678 · +31 6 12345678 · 06 12345678 · 0612345678 · 0031612345678 · +31-6-12345678 · +31.6.12345678
  search      https://www.google.com/search?q=...
```

- **type**: mobile, landline, VoIP, toll-free, premium… VoIP numbers are a classic sign of a throwaway.
- **carrier**: the network the number range was *originally* assigned to (people port numbers, so treat it as a hint).
- **location / timezone**: for landlines this is often down to the city.
- **formats**: every way people write the number. Searching only `+31612345678` misses the forum post that says `06-12345678`; the search link ORs the common variants together.
- **links**: open WhatsApp / Telegram chats or web searches for the number in one click.

Built on Google's [libphonenumber](https://github.com/google/libphonenumber) metadata, so it works fully offline.

```bash
pip install git+https://github.com/alonized/phone-intel
phone-intel 0201234567 --region NL
phone-intel +442071838750 +12025550123 --json
```

MIT
