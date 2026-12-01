import sys

HOME = "github.com/woosal1337/ai-recap"

if sys.version_info < (3, 12):
    raise SystemExit(
        "airecap needs Python 3.12 or later. Run it with uv, which gets one: "
        "uvx --from git+https://" + HOME + " airecap"
    )
