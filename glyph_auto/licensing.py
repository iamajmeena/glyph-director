"""Glyph Motions Auto licensing: 7-day trial + signed licence leases.

What this does (client side, offline-verifiable):
  * A licence is a signed lease  GMA1.<payload>.<signature>  issued by the owner's
    private key (tools/license_issuer.py). The app only holds PUBLIC keys, so a
    customer cannot mint a lease. Monthly plans = short lease renewed each month;
    yearly / lifetime = long lease.
  * An explicit Start-trial action begins a 7-day trial. The start time is kept in
    several places and clock roll-back is detected.
  * Paid operations call require_entitlement() inside the worker/engine, not only
    in the GUI. Preview and editing existing clips stay free so a lapsed customer
    never loses work.

Honest limits (see docs/LICENSING.md): no desktop licence is uncrackable, a local
trial can be reset by a determined user, and the server-side trial/activation
service is a later phase. This module never contains a private key and has NO
environment-variable or debug bypass. Enforcement is ON only when public keys are
configured (release builds are checked by tools/release_check.py).
"""
import base64, hashlib, json, os, pathlib, re, sys, time, uuid

from . import ed25519

PRODUCT = 'glyph-motions-auto'
# Hex-encoded 32-byte Ed25519 PUBLIC keys. Filled in at release time with the key
# printed by `tools/license_issuer.py keygen`. Empty = development build, not enforced.
PRODUCTION_PUBLIC_KEYS = ('7e768b697a3de0034dbb9ffc282c3035466282cd7761a5622cdb7f94a74acc75',)
TRIAL_DAYS = 7
DEFAULT_GRACE_DAYS = 3
CLOCK_ROLLBACK_TOLERANCE = 24 * 3600
PURCHASE_URL = 'https://editorsgurukul.com/glyph-motions-auto'
# 18 Dec 2026 growth plan: trials are registered with an email on the licence server (one per email + device).
LICENSE_SERVER = 'https://gma-license.rockstaraj1997.workers.dev'
EMAIL_RE = re.compile(r'^[^\s@]{1,64}@[^\s@]{1,190}\.[A-Za-z]{2,24}$')
# Actions that create or change generated work. Previewing and editing / undoing
# clips that already exist stay free on purpose.
PAID_ACTIONS = frozenset({'create_motion_text', 'insert_preview', 'generate', 'restyle', 'apply_silence'})
DAY = 86400


class LicenseError(RuntimeError):
    def __init__(self, message, code='license'):
        super().__init__(message)
        self.code = code


def _b64e(raw):
    return base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=')


def _b64d(text):
    return base64.urlsafe_b64decode(text + '=' * (-len(text) % 4))


def encode_lease(payload, secret):
    """Issuer side: sign a lease dict. Used by tools/license_issuer.py and tests."""
    body = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('utf-8')
    return 'GMA1.%s.%s' % (_b64e(body), _b64e(ed25519.sign(secret, body)))


def decode_lease(token, public_keys):
    """Return the payload dict of a correctly signed lease, else raise LicenseError."""
    try:
        prefix, body_text, sig_text = token.strip().split('.')
        if prefix != 'GMA1':
            raise ValueError
        body, signature = _b64d(body_text), _b64d(sig_text)
        payload = json.loads(body.decode('utf-8'))
    except (ValueError, AttributeError, UnicodeDecodeError):
        raise LicenseError('That does not look like a Glyph Motions Auto licence key.', 'invalid') from None
    if not any(ed25519.verify(bytes.fromhex(k), body, signature) for k in public_keys):
        raise LicenseError('This licence key is not valid (signature check failed).', 'invalid')
    if payload.get('product') != PRODUCT:
        raise LicenseError('This licence key is for a different product.', 'invalid')
    for field in ('plan', 'issued', 'not_after'):
        if field not in payload:
            raise LicenseError('This licence key is incomplete.', 'invalid')
    return payload


def device_id():
    """Stable per-PC code (hash, no personal data). Shown to the customer so a
    device-locked licence can be issued if they ask for one."""
    raw = ''
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Cryptography') as key:
            raw = str(winreg.QueryValueEx(key, 'MachineGuid')[0])
    except Exception:
        raw = ''
    if not raw and sys.platform == 'darwin':
        try:
            import subprocess
            out = subprocess.run(['ioreg', '-rd1', '-c', 'IOPlatformExpertDevice'], capture_output=True, text=True, timeout=10).stdout
            match = re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"', out)
            raw = match.group(1) if match else ''
        except Exception:
            raw = ''
    if not raw:
        raw = str(uuid.getnode())
    return hashlib.sha256((PRODUCT + '|' + raw).encode()).hexdigest()[:20]


class Store:
    """Keeps the licence + trial markers. Several locations are kept in sync and the
    earliest trial start / latest seen time win, so deleting one copy does not help.
    """
    def __init__(self, primary=None, mirrors=None, registry=True):
        if primary is None:
            from .runtime import DATA
            primary = DATA / 'license' / 'state.json'
        self.primary = pathlib.Path(primary)
        if mirrors is None:
            mirrors = []
            program_data = os.environ.get('PROGRAMDATA')
            if program_data:
                mirrors.append(pathlib.Path(program_data) / 'GlyphMotionsAuto' / '.lic')
            elif sys.platform == 'darwin':
                mirrors.append(pathlib.Path('/Users/Shared/GlyphMotionsAuto/.lic'))
        self.mirrors = [pathlib.Path(m) for m in mirrors]
        self.registry = registry and os.name == 'nt'

    def _paths(self):
        return [self.primary, *self.mirrors]

    @staticmethod
    def _read(path):
        try:
            data = json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _read_registry(self):
        if not self.registry:
            return {}
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\GlyphMotionsAuto') as key:
                return json.loads(winreg.QueryValueEx(key, 'state')[0])
        except Exception:
            return {}

    def load(self):
        merged = {}
        sources = [self._read(p) for p in self._paths()] + [self._read_registry()]
        starts = [s['trial_start'] for s in sources if isinstance(s.get('trial_start'), (int, float))]
        seen = [s['last_seen'] for s in sources if isinstance(s.get('last_seen'), (int, float))]
        tokens = [s for s in sources if s.get('token')]
        merged['trial_start'] = min(starts) if starts else None
        merged['last_seen'] = max(seen) if seen else None
        merged['token'] = max(tokens, key=lambda s: s.get('token_saved', 0))['token'] if tokens else ''
        merged['token_saved'] = max((s.get('token_saved', 0) for s in tokens), default=0)
        emails = [s['trial_email'] for s in sources if s.get('trial_email')]
        if emails:
            merged['trial_email'] = emails[0]
            merged['trial_pending'] = any(s.get('trial_pending') for s in sources)
        if any(s.get('first_job_sent') for s in sources):
            merged['first_job_sent'] = True
        return merged

    def save(self, state):
        text = json.dumps(state, sort_keys=True)
        for path in self._paths():
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                tmp = path.with_suffix(path.suffix + '.tmp')
                tmp.write_text(text, encoding='utf-8')
                tmp.replace(path)
            except OSError:
                pass
        if self.registry:
            try:
                import winreg
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r'Software\GlyphMotionsAuto') as key:
                    winreg.SetValueEx(key, 'state', 0, winreg.REG_SZ, text)
            except Exception:
                pass


def _keys(public_keys):
    return tuple(PRODUCTION_PUBLIC_KEYS if public_keys is None else public_keys)


def _status(state, allowed, message, **extra):
    result = {'state': state, 'allowed': allowed, 'message': message, 'device_id': device_id()}
    result.update(extra)
    return result


def status(now=None, store=None, public_keys=None, record=True):
    """Current entitlement. Never raises. `allowed` says whether paid actions run."""
    now = time.time() if now is None else float(now)
    keys = _keys(public_keys)
    if not keys:
        return _status('dev', True, 'Development build: licensing is not configured.')
    store = store or Store()
    saved = store.load()
    last_seen = saved.get('last_seen')
    if last_seen is not None and now < last_seen - CLOCK_ROLLBACK_TOLERANCE:
        return _status('tampered', False, "Your computer's date/time is earlier than the last time this app ran. "
                       'Set the correct date and time, then try again.')
    if record and (last_seen is None or now > last_seen):
        saved['last_seen'] = now
        store.save(saved)
    token = saved.get('token')
    if token:
        try:
            lease = decode_lease(token, keys)
        except LicenseError as exc:
            return _status('invalid', False, str(exc))
        locked_to = lease.get('device')
        if locked_to and locked_to != device_id():
            return _status('wrong_device', False, 'This licence is locked to a different computer. '
                           'Send your Device code to support to move it.', plan=lease['plan'])
        not_after = float(lease['not_after'])
        grace = float(lease.get('grace_days', DEFAULT_GRACE_DAYS)) * DAY
        left = (not_after - now) / DAY
        info = {'plan': lease['plan'], 'expires': not_after, 'days_left': max(0.0, left), 'license_id': lease.get('license_id', '')}
        if lease['plan'] == 'trial':
            if now <= not_after:
                return _status('trial', True, 'Free trial: %d day(s) left.' % (int(left) + 1), **info)
            return _status('trial_expired', False, 'Your %d-day free trial has ended. Buy a licence at %s to continue. '
                           'Your existing clips are safe and still editable.' % (TRIAL_DAYS, PURCHASE_URL), **info)
        if now <= not_after:
            soon = ' Renew soon to avoid interruption.' if left <= 5 and lease['plan'] != 'lifetime' else ''
            return _status('licensed', True, 'Licence active (%s), %d day(s) left.%s' % (lease['plan'], int(left) + 1, soon), **info)
        if now <= not_after + grace:
            return _status('grace', True, 'Your %s licence has ended. Renew now: a few grace days remain.' % lease['plan'], **info)
        return _status('expired', False, 'Your %s licence has ended. Renew at %s to keep creating motion text. '
                       'Your existing clips are safe and still editable.' % (lease['plan'], PURCHASE_URL), **info)
    start = saved.get('trial_start')
    if start is None:
        return _status('no_trial', False, 'Start your free %d-day trial, or enter a licence key.' % TRIAL_DAYS)
    left = (start + TRIAL_DAYS * DAY - now) / DAY
    if left > 0:
        return _status('trial', True, 'Free trial: %d day(s) left.' % (int(left) + 1), plan='trial', days_left=left,
                       expires=start + TRIAL_DAYS * DAY)
    return _status('trial_expired', False, 'Your %d-day free trial has ended. Buy a licence at %s to continue. '
                   'Your existing clips are safe and still editable.' % (TRIAL_DAYS, PURCHASE_URL), plan='trial', days_left=0.0)


def _post_trial(email, whatsapp, device, timeout=12):
    import urllib.request, urllib.error
    body = json.dumps({'email': email, 'whatsapp': whatsapp, 'device': device, 'source': 'app'}).encode()
    req = urllib.request.Request(LICENSE_SERVER + '/trial', body, {'content-type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as exc:
        if exc.code not in (400, 409):
            raise OSError('licence server unavailable (%s)' % exc.code)   # treated as offline: local trial
        try:
            return json.loads(exc.read().decode())
        except ValueError:
            raise OSError('licence server answer unreadable')


def send_event(name, lines=0, store=None, post=None):
    """Anonymous funnel count (first_job / job / silence) in a background thread. Never blocks or fails a job."""
    import threading
    def run():
        try:
            st = store or Store()
            data = st.load()
            ev = name
            if name == 'job' and not data.get('first_job_sent'):
                ev = 'first_job'
            body = json.dumps({'name': ev, 'device': device_id(), 'lines': int(lines or 0)}).encode()
            if post:
                post(body)
            else:
                import urllib.request
                urllib.request.urlopen(urllib.request.Request(LICENSE_SERVER + '/event', body, {'content-type': 'application/json'}), timeout=8).read()
            if ev == 'first_job':
                data = st.load(); data['first_job_sent'] = True; st.save(data)
        except Exception:
            pass
    t = threading.Thread(target=run, daemon=True); t.start()
    return t


def sync_pending_trial(store=None, public_keys=None, post=_post_trial):
    """An offline trial is registered with its email the next time the app is online. Never raises."""
    store = store or Store()
    state = store.load()
    if not state.get('trial_pending') or not state.get('trial_email') or state.get('token'):
        return None
    try:
        answer = post(state['trial_email'], '', device_id())
    except Exception:
        return None
    state['trial_pending'] = False
    store.save(state)
    if answer and answer.get('key'):
        try:
            return activate(answer['key'], store=store, public_keys=public_keys)
        except LicenseError:
            return None
    return None


def start_trial(now=None, store=None, public_keys=None, email=None, whatsapp='', post=_post_trial):
    """Explicit user action. Idempotent: a second call never restarts the trial.

    With an email (18 Dec 2026) the trial is registered on the licence server, which returns a 7-day key locked
    to this computer. One trial per email and per computer. Offline: the local trial starts and the email is
    kept, so it is registered later; the user is never blocked by a network problem."""
    now = time.time() if now is None else float(now)
    store = store or Store()
    if email is not None:
        email = email.strip().lower()
        if not EMAIL_RE.match(email):
            raise LicenseError('Enter a valid email address to start the free trial.', 'email')
        try:
            answer = post(email, (whatsapp or '').strip(), device_id())
        except LicenseError:
            raise
        except Exception:
            answer = None   # offline: fall through to the local trial below
        if answer is not None:
            if not answer.get('key'):
                raise LicenseError(answer.get('error') or 'Could not start the trial.', 'trial_refused')
            state = store.load(); state['trial_email'] = email; store.save(state)
            return activate(answer['key'], now, store, public_keys)
        state = store.load(); state['trial_email'] = email; state['trial_pending'] = True; store.save(state)
    state = store.load()
    if state.get('trial_start') is None:
        state['trial_start'] = now
        state['last_seen'] = max(now, state.get('last_seen') or 0)
        store.save(state)
    return status(now, store, public_keys)


def activate(token, now=None, store=None, public_keys=None):
    """Verify and store a licence key. Raises LicenseError with a clear reason."""
    now = time.time() if now is None else float(now)
    keys = _keys(public_keys)
    if not keys:
        raise LicenseError('This is a development build: licensing is not configured.', 'dev')
    lease = decode_lease(token, keys)
    if lease.get('device') and lease['device'] != device_id():
        raise LicenseError('This licence is locked to a different computer.', 'wrong_device')
    grace = float(lease.get('grace_days', DEFAULT_GRACE_DAYS)) * DAY
    if now > float(lease['not_after']) + grace:
        raise LicenseError('This licence key has already expired.', 'expired')
    store = store or Store()
    state = store.load()
    if state.get('token'):
        try:
            if float(decode_lease(state['token'], keys)['issued']) > float(lease['issued']):
                raise LicenseError('A newer licence key is already installed.', 'older')
        except LicenseError as exc:
            if exc.code == 'older':
                raise
    state['token'] = token.strip()
    state['token_saved'] = now
    state['last_seen'] = max(now, state.get('last_seen') or 0)
    store.save(state)
    return status(now, store, keys)


def require_entitlement(action, now=None, store=None, public_keys=None):
    """Call at the start of every paid operation. Raises LicenseError when not allowed."""
    if action not in PAID_ACTIONS:
        return None
    result = status(now, store, public_keys)
    if not result['allowed']:
        raise LicenseError(result['message'], result['state'])
    return result
