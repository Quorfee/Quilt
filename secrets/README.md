# Quilt Secrets Convention (SOPS + age)

## Key Placement
- Store the private `age` key **outside** the repository, e.g. `/etc/quilt/age-key.txt` (`chmod 0600`, owned by root or the service user).
- Point `SOPS_AGE_KEY_FILE` at that path on the host or in a restricted systemd/Compose environment.
- Never commit private keys, plaintext `.env`, or generated `.dlt/secrets.toml` files.

## Setup Flow
1. Generate an `age` keypair on the NUC:
   ```bash
   age-keygen -o /etc/quilt/age-key.txt
   chmod 0600 /etc/quilt/age-key.txt
   ```
2. Copy `secrets/.sops.yaml.example` to `secrets/.sops.yaml` and replace the recipient with your `age1...` public key.
3. Create a local plaintext dotenv draft outside Git, encrypt it with SOPS:
   ```bash
   sops --encrypt --input-type dotenv --output-type dotenv /tmp/quilt.env > secrets/quilt.env.sops
   rm -f /tmp/quilt.env
   ```
4. For future rotation, run `sops secrets/quilt.env.sops`.

## Runtime Injection vs. Agent Access
- Prefer injecting decrypted env vars at process/service start (`sops exec-env` or host unit).
- `local.agent` must **not** have read permissions on `/etc/quilt/age-key.txt` or raw secret files.
