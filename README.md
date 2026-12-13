# Islam Network Doctor

An open-source, dependency-free Python network diagnostic utility maintained under the Islamsh98 GitHub account. Version 0.1.0 is an early command-line prototype, not a finished desktop application.

## Features
- System DNS resolution and timing
- Four-packet ping using the operating system's utility
- Single TCP connection test with latency measurement
- Optional traceroute (up to 12 hops)
- Local JSON reports; no telemetry or uploads

## Getting started
Python 3.10+ is required. Ping and traceroute depend on operating system utilities. On Windows use PowerShell:

```powershell
python network_doctor.py 192.168.1.1 --port 80
python network_doctor.py example.com --trace --output report.json
python -m unittest discover -s tests -v
```

Choose a target you own or are authorized to test. Local targets can be diagnosed without an internet connection. DNS timing reflects system resolution (including caching), not necessarily a direct DNS server query. TCP success does not establish HTTP or TLS health; ping failure may reflect firewall policy. Reports may contain network addresses; review before sharing.

## Roadmap
- Arabic/English desktop GUI
- Read-only MikroTik integration
- Wi-Fi metrics and authorized LAN inventory
- Ongoing monitoring, installer and richer reporting

These roadmap features are not implemented in 0.1.0. Windows execution is not yet verified.

## المساعدة بالعربية
أداة أولية لتشخيص الشبكات تعمل من سطر الأوامر. استخدم عنوان جهاز تملكه أو لديك إذن بفحصه. تفحص الأداة DNS وPing واتصال TCP ويمكنها حفظ تقرير JSON محليًا. الواجهة الرسومية ودعم MikroTik ضمن خطة التطوير وليسا متاحين بعد.

## License
MIT. See LICENSE.
