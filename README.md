# myip-cli

Show your **public IPv4 and IPv6** and your **local addresses** from the terminal, and classify any IP address (public, private, CGNAT, link-local...).

Single Python file, standard library only. Works on Windows, macOS and Linux.

## Usage

```bash
python myip.py
```

```
Public IPv4  203.0.113.42
Public IPv6  2001:db8:85a3::8a2e:370:7334
Local IPv4   192.168.1.23
Local IPv6   2001:db8:85a3::1c2f
Hostname     my-laptop
```

Machine-readable output:

```bash
python myip.py --json
```

Classify any address:

```bash
python myip.py --check 100.64.1.1
# 100.64.1.1: IPv4, shared (carrier-grade NAT)

python myip.py --check fe80::1
# fe80::1: IPv6, link-local
```

## How it works

- **Public addresses** come from plain-text "what is my IP" endpoints (ipify, icanhazip), queried separately over IPv4 and IPv6. If one fails, the next is tried.
- **Local addresses** are found by asking the OS which interface it would use to reach the internet. A UDP socket is "connected" but no packet is sent.
- **Classification** uses Python's `ipaddress` module, with an explicit check for `100.64.0.0/10`, the shared range used by carrier-grade NAT (Python reports it as neither private nor global).

If "Public IPv6" says *not available*, your connection or your provider doesn't offer IPv6.

## Want more than the address?

This script only shows the raw addresses. To see the provider, approximate location and what your browser reveals alongside your IP (WebRTC leaks, time zone vs IP location, etc.), use the web version: **[What Is My IP Address](https://what-is-my-adresse-ip.com/)**. To look up details about any other address, there's also an **[IP lookup tool](https://what-is-my-adresse-ip.com/ip-lookup/)**.

## Privacy

The only network requests are to the public-IP endpoints listed in `ENDPOINTS`. Nothing is stored or sent anywhere else.

## License

[MIT](LICENSE)
