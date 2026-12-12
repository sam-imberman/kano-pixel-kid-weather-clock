# Kano Pixel Kit — MicroPython workflow helpers.
# Override the port with:  make deploy PORT=/dev/cu.usbserial-XXXX

PORT     ?= $(firstword $(wildcard /dev/cu.usbserial-*))
VENV     := .venv
ESPTOOL  := $(VENV)/bin/esptool --port $(PORT)
MPREMOTE := $(VENV)/bin/mpremote connect $(PORT)
FIRMWARE ?= $(firstword $(wildcard firmware/*.bin))
BACKUP   := backup/kano-original-firmware.bin

.PHONY: help venv info backup flash deploy repl reset run restore-kano

help:
	@echo "make venv          create .venv with esptool + mpremote"
	@echo "make info          show chip / flash info"
	@echo "make backup        dump the entire flash to $(BACKUP)"
	@echo "make flash         erase + write MicroPython ($(FIRMWARE))"
	@echo "make deploy        copy src/ to the board and reset"
	@echo "make repl          open a MicroPython REPL (Ctrl-] to exit)"
	@echo "make run F=x.py    run a local file on the board without copying"
	@echo "make restore-kano  write $(BACKUP) back (restores Kano firmware)"

venv:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install -q esptool mpremote

info:
	$(ESPTOOL) flash-id

backup:
	@mkdir -p backup
	$(ESPTOOL) -b 230400 read-flash 0 ALL $(BACKUP)
	cd backup && shasum -a 256 $(notdir $(BACKUP)) | tee $(notdir $(BACKUP)).sha256

flash:
	@test -n "$(FIRMWARE)" || (echo "Put a MicroPython .bin in firmware/ first"; exit 1)
	$(ESPTOOL) erase-flash
	$(ESPTOOL) -b 230400 write-flash 0x1000 $(FIRMWARE)

deploy:
	@test -f src/config.py || (echo "Copy src/config.example.py to src/config.py and fill it in"; exit 1)
	$(MPREMOTE) cp $(filter-out src/config.example.py,$(wildcard src/*.py)) : + reset

repl:
	$(MPREMOTE) repl

reset:
	$(MPREMOTE) reset

run:
	$(MPREMOTE) run $(F)

restore-kano:
	$(ESPTOOL) -b 230400 write-flash 0x0 $(BACKUP)
