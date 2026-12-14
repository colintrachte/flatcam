# Install on Ubuntu(-like) systems
.PHONY: install_dependencies install remove

# Install system dependencies with apt and Python modules in the checkout venv.
install_dependencies:
	sh ./setup_ubuntu.sh

USER_ID ?= $(shell id -u)
ASSET_PATH := assets/linux
INSTALL_PATH := /usr/share/flatcam-beta

ifeq ($(USER_ID),0)
APP_ROOT := $(INSTALL_PATH)
APPS_PATH := /usr/share/applications
else
APP_ROOT := $(CURDIR)
APPS_PATH := $(or $(XDG_DATA_HOME),$(HOME)/.local/share)/applications
endif

# Check the required Python version only for installation. Removing a launcher
# must still work if the original interpreter has been removed.
install:
	@python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else "Python 3.11 or newer is required")'
ifeq ($(USER_ID),0)
	@echo "Installing it system-wide"
	install -d "$(INSTALL_PATH)" /usr/local/bin
	# Copy runtime sources only. A checkout venv is not relocatable.
	cp -R *.py appCommon appEditors appGUI appHandlers appObjects appParsers appPlugins \
		assets descartes flatcam_core flatcam_service libs locale preprocessors tclCommands \
		requirements.txt LICENSE "$(INSTALL_PATH)/"
	python3 -m venv "$(INSTALL_PATH)/.venv"
	"$(INSTALL_PATH)/.venv/bin/python" -m pip install -r "$(INSTALL_PATH)/requirements.txt"
	ln -sf "$(INSTALL_PATH)/$(ASSET_PATH)/flatcam-beta" /usr/local/bin/flatcam-beta
else
	@echo "Installing locally for $(USER) only"
endif
	install -d "$(APPS_PATH)"
	@awk -v root="$(APP_ROOT)/$(ASSET_PATH)" \
		'/^Exec=/ { print "Exec=\"" root "/flatcam-beta\""; next } \
		 /^Icon=/ { print "Icon=" root "/icon.png"; next } { print }' \
		"$(ASSET_PATH)/flatcam-beta.desktop" > "$(APPS_PATH)/flatcam-beta.desktop"

remove:
ifeq ($(USER_ID),0)
	@echo "Uninstalling it system-wide"
	rm -rf "$(INSTALL_PATH)"
	rm -f /usr/local/bin/flatcam-beta
else
	@echo "Uninstalling only for $(USER) user"
endif
	rm -f "$(APPS_PATH)/flatcam-beta.desktop"
