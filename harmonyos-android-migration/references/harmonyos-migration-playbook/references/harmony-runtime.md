# HarmonyOS runtime diagnosis

The following are Thunderbird migration observations. Confirm them against the active SDK and current call path.

## TLS and networking

- When TLS reports missing socket/bind state, instrument bind and connect separately. Some SDK paths require binding a local address before `connect` and explicit supported protocols.
- Android STARTTLS flows do not automatically imply a one-to-one HarmonyOS socket upgrade API. Confirm current platform support; if behavior must change, preserve the user-visible security contract and document the adaptation.
- A request that appears hung needs stage logs and a deterministic timeout path. Do not assume a timeout strategy works if the scheduling context itself is stalled.

### Real-device TLSSocket receive failure (proven platform defect, Mate system build)

Symptom chain on a physical phone against any TLS endpoint (incl. `www.qq.com:443`):
`bind ok → TLS handshake ok → send ok → 'message' callback never delivers any byte`, while the
system `@ohos.net.http` stack fetches HTTPS fine at the same moment and the identical
TLSSocket code passes on the emulator.

Bisection procedure (ship a probe page, launch via want param, e.g. `--ps tlsProbe 1`):

1. control `http.request('https://...')` — if this also fails, the device network is the problem;
2. TLSSocket to a well-known HTTPS host with an HTTP GET — if handshake succeeds but zero bytes
   arrive, the TLSSocket receive path is broken on that system build;
3. confirm on the emulator with the same code before blaming the app.

Related real bugs to fix BEFORE attributing to the platform (each bit us once):

- `TLSSocket.send`/`TCPSocket.send` on real devices rejected ArrayBuffer slices copied from
  Uint8Array (`"data is not string"`); line protocols should send plain strings
  (`tls.send(str)`, `tcp.send({ data: str })`).
- Servers that reject credentials (163/QQ IMAP with a login password) may half-close without
  firing `close`; treat `message` with 0 length as peer-closed to fail fast, and surface a
  provider-specific hint (authorization code / 授权码) instead of a raw timeout.
- IPv6-preferred networks can blackhole the AAAA path: resolve with
  `connection.getAddressesByName` and prefer an A record; Coremail servers do not require SNI,
  so IP-direct connect still passes certificate validation.

## IME and asynchronous callbacks

If work triggered from `TextInput.onSubmit` produces no logs or completion:

1. prove the synchronous callback ran;
2. log before and after the asynchronous boundary;
3. compare with the same operation triggered by a normal button;
4. keep IME handling synchronous if the current SDK reproduces the stall, and move business execution to a verified callback path.

Do not universalize this behavior without a current reproduction.

## Component state

- If an externally changed value is not rendered, verify whether the ArkUI component is controlled by that state or only initialized from it.
- If a static theme lookup does not redraw, establish a real observed state dependency and verify the rendered color after switching.

Verification must include the actual runtime path, not only compilation or a matching function name.
