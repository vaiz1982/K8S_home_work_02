<<<<<<< HEAD
=======





# 📊 Kubernetes HPA + Metrics Server Fix (EC2 / kubeadm Cluster)

## 🚀 Overview
This project fixes a broken Kubernetes Horizontal Pod Autoscaler (HPA) setup in an EC2-based Kubernetes cluster where CPU metrics were missing due to a misconfigured metrics-server causing HPA to show `cpu: <unknown>/30%` and fail to autoscale.

## ❌ Problem
HPA was not working because Kubernetes could not retrieve CPU metrics. Commands like `kubectl top nodes` and `kubectl top pods -n homework-2` failed or returned no data, and HPA status showed `cpu: <unknown>/30%`, meaning autoscaling was disabled.

## 🔍 Root Cause
Metrics-server was installed but could not communicate with kubelets due to EC2/kubeadm networking and TLS issues, mainly self-signed kubelet certificates and internal IP resolution mismatch.

## 🛠️ Fix Applied
Metrics-server deployment was edited using `kubectl edit deployment metrics-server -n kube-system` and the following flags were added inside `containers.args`:

```yaml id="argsfix"
- --kubelet-insecure-tls
- --kubelet-preferred-address-types=InternalIP









args:
  - --cert-dir=/tmp
  - --secure-port=10250
  - --kubelet-preferred-address-types=InternalIP
  - --kubelet-insecure-tls










kubectl get pods -n kube-system | grep metrics
kubectl top nodes
kubectl top pods -n homework-2
kubectl get hpa -n homework-2










>>>>>>> dc71665 (instllArgoCD)
### 12. `ImagePullBackOff` on `busybox` — wrong default registry
On this node, unqualified image names (e.g. `busybox`, no registry
prefix) were resolving against `quay.io` instead of `docker.io`, and
`quay.io/busybox` doesn't exist → 404. **This masked itself as a DNS
problem** for a long time, because the load-generator pod could never
even start, so `wget` inside it never ran.

Check the node's default search registries:
```bash
cat /etc/containers/registries.conf.d/*.conf 2>/dev/null
```
**Fix — always use a fully-qualified image name**, regardless of node
config:
```bash
--image=docker.io/library/busybox:latest
```
**Fix for the node itself** — set explicitly in
`/etc/containers/registries.conf`:
```toml
unqualified-search-registries = ["docker.io", "quay.io"]
```
Worth baking this into `k8s-setup.sh` for any new node:
```bash
sudo tee -a /etc/containers/registries.conf > /dev/null << 'EOF'
unqualified-search-registries = ["docker.io", "quay.io"]
EOF
```

### 13. `git commit` fails with "Author identity unknown"
Git needs identity set once per machine before any commit works, even
with SSH already authenticated to GitHub — SSH proves *who can push*,
this config decides *who gets credited* on each commit:
```bash
git config --global user.email "you@example.com"
git config --global user.name "Your Name"
```

### 14. `git push` fails with `src refspec main does not match any`
Means there are no commits yet on that branch — `git branch -M main`
only renames a branch, it doesn't create a commit. Run `git log
--oneline` to confirm a commit actually exists before pushing.

### 15. `Permission denied (publickey)` over SSH
Check, in order:
```bash
ssh-add -l                 # is the key loaded in the agent?
cat ~/.ssh/id_ed25519.pub  # does this match what's registered on the remote/GitHub?
ssh -vT git@github.com     # verbose mode shows exactly which key is offered
```
For a brand-new node, remember the public key must be manually added to
that node's `~/.ssh/authorized_keys` (or to GitHub's SSH keys page) —
generating a key pair alone doesn't grant access anywhere.

### 16. Leftover pods block `kubectl run --rm`
If a `kubectl run ... --rm` session is interrupted (Ctrl+C) before it
finishes, the pod may not get cleaned up, and the next `kubectl run
<same-name>` fails with `AlreadyExists`. Clean up manually:
```bash
kubectl delete pod <name> --grace-period=0 --force
```
Or avoid the problem entirely by giving each throwaway pod a unique name:
```bash
kubectl run load-gen-$(date +%s) --rm ...
```

---

## General debugging order for "it's not working"

1. `kubectl get pod -n <ns>` — is it even `Running`?
2. `kubectl describe pod <name> -n <ns>` — check `Events` at the bottom.
3. `kubectl logs <name> -n <ns>` (add `--previous` if it already restarted).
4. `kubectl exec -it <name> -n <ns> -- sh` — test connectivity/DNS from
   *inside* the cluster, not from the host.
5. `kubectl get svc,ep -n <ns>` — confirm the Service has real endpoints
   and the `selector` matches the pod's actual `labels`.
<<<<<<< HEAD
=======



>>>>>>> dc71665 (instllArgoCD)
