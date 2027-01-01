# Questions about Beonux

### Why try it if I already use Arch or CachyOS?

Try the way windows move. Open a third app and scroll back to the first. Your work keeps its shape. The image also separates the system files you boot from the tools you install for individual projects.

### Where do my apps go?

Start with a trusted AppImage in `~/Applications`. Apps following XDG conventions store preferences in `~/.config` and data in `~/.local/share`. For pacman or AUR builds, use an Arch Distrobox. Review packages carefully. A container can access your home directory.

### How do updates work?

An update goes beside the version in use, and only when you ask. If a new version does not start, the computer starts the one before. We have tested this in virtual computers. Keep a separate backup of your own files.

### What is missing from 0.0.1?

There is no web browser and no screen reader. NVIDIA cards are not supported yet. Steam and other apps that need the older X11 display system will not open.

You cannot share your screen in a call yet, or type Chinese, Japanese or Korean. The system speaks English and French, and no other language yet.

### Does the desktop phone home?

First-login seeding runs offline. After that, the desktop asks time servers for the time, GitHub for updates and Flathub for the list of apps. The weather is off until you turn it on. The assistant is off until you set it up, and its model runs on your own computer. Run `ss -tulnp` and inspect outbound connections separately before making a privacy claim.

### What does post-quantum mean here?

It describes SSH key exchange with a compatible server. Check the algorithm negotiated for the connection. Other traffic, files on disk and login credentials need their own protections. See [OpenSSH’s guide](https://www.openssh.com/pq.html).
