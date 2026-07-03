from flask import Flask, jsonify
import os
import threading
import time

app = Flask(__name__)

state = {
    'started': False,
    'ready': False,
    'alive': True,
    'started_at': time.time(),
}

STARTUP_DELAY = int(os.getenv('STARTUP_DELAY', '20'))
READY_DELAY = int(os.getenv('READY_DELAY', '8'))
FAIL_LIVENESS_AFTER = int(os.getenv('FAIL_LIVENESS_AFTER', '0'))


def lifecycle():
    time.sleep(STARTUP_DELAY)
    state['started'] = True
    time.sleep(max(0, READY_DELAY - STARTUP_DELAY))
    state['ready'] = True
    if FAIL_LIVENESS_AFTER > 0:
        time.sleep(FAIL_LIVENESS_AFTER)
        state['alive'] = False


threading.Thread(target=lifecycle, daemon=True).start()


@app.get('/')
def index():
    return jsonify({
        'service': 'probes-demo',
        'endpoints': ['/healthz', '/readyz', '/startupz'],
        'state': state,
    })


@app.get('/healthz')
def healthz():
    if state['alive']:
        return jsonify({'status': 'ok', 'type': 'liveness'})
    return jsonify({'status': 'failed', 'type': 'liveness'}), 500


@app.get('/readyz')
def readyz():
    if state['ready']:
        return jsonify({'status': 'ready', 'type': 'readiness'})
    return jsonify({'status': 'not-ready', 'type': 'readiness'}), 503


@app.get('/startupz')
def startupz():
    if state['started']:
        return jsonify({'status': 'started', 'type': 'startup'})
    return jsonify({'status': 'starting', 'type': 'startup'}), 503


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
