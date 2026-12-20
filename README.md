# Photon PUN2 · HTML port

A browser-side port foundation for [Photon-PUN2-Python](https://github.com/unomyths442-lang/Photon-PUN2-Python-save-fork-). This repository currently provides a static playground, a subset of the source project's GpBinaryV18 scalar codec, and lightweight PUN-style `PhotonView` / `PhotonNetwork` data-model classes.

## Run the room browser (requires Python 3.10+)

The browser cannot open Photon ENet/UDP sockets. `server.py` therefore serves the HTML and uses the bundled upstream Python Photon client as a local bridge. Refresh connects to the read-only lobby using the pinned Chicken Gun app/version/region from the supplied example.

```bash
python3 server.py
```

Open `http://localhost:8000`. Press **Обновить** or **F5** to request the room list. The bridge needs outbound access to Photon servers. Set `PHOTON_APP_ID`, `PHOTON_APP_VERSION`, and `PHOTON_REGION` environment variables to override defaults. The browser won't join rooms or display player identities/password credentials beyond the room's `ps` property, matching the supplied viewer.

## Tests

```bash
npm test
```

No third-party Python packages or npm install are required.

## Current scope

The playground encodes and decodes null, booleans, strings, 32-bit integers, and finite floating-point numbers as GpBinaryV18 typed values. `src/protocol.js` exposes `encodeValue`, `encodeArguments`, `decodeValues`, `PhotonTypes`, `PhotonView`, and `PhotonNetwork`.

This is **not yet a Photon Cloud client**. The Python original uses ENet/UDP, which browser JavaScript cannot open directly. Production browser connectivity needs Photon-compatible secure WebSocket framing/operations plus authentication, encryption, room lifecycle, event handling, and the PUN payload mappings. The UI deliberately labels its output as local-only so bytes are not mistaken for a live server exchange.

## License

MIT, following the source project's license. See [LICENSE](LICENSE).
