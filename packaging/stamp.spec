# RPM recipe for Stamp, built from snapshots of upstream's main branch by .github/workflows/upstream-rpm.yml.
# Upstream (gitlab.gnome.org/jbrummer/stamp) has no releases yet, so every build is a snapshot of one commit.
# The workflow passes the values below; the defaults only keep tools like builddep working.
%{!?commit:%global commit 0000000000000000000000000000000000000000}
%{!?snapshot_version:%global snapshot_version 0}
%{!?build_number:%global build_number 0}
# Fedora's evolution-ews-core version on the build machine (e.g. 3.62.1); its source supplies the headers.
%{!?ews_version:%global ews_version 0.0.0}
%global ews_series %(echo %{ews_version} | cut -d. -f1,2)
%global ews_next_series %(echo %{ews_version} | awk -F. '{print $1"."$2+1}')

Name:           stamp
Version:        %{snapshot_version}
Release:        %{build_number}%{?dist}
Summary:        Mail, calendar and contacts client for GNOME
License:        GPL-3.0-or-later
URL:            https://gitlab.gnome.org/jbrummer/stamp
# Made by the workflow with git archive from upstream's repository, with the top folder stamp-<commit>.
Source0:        %{name}-%{commit}.tar.gz
# Fedora ships evolution-ews's libraries but not its headers; Stamp's own helper script makes them from this source.
Source1:        https://download.gnome.org/sources/evolution-ews/%{ews_series}/evolution-ews-%{ews_version}.tar.xz

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  gettext
BuildRequires:  python3
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  evolution-ews-core = %{ews_version}
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.4
BuildRequires:  pkgconfig(camel-1.2)
BuildRequires:  pkgconfig(gsettings-desktop-schemas)
BuildRequires:  pkgconfig(gstreamer-1.0)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(libedataserver-1.2)
BuildRequires:  pkgconfig(libedataserverui4-1.0)
BuildRequires:  pkgconfig(libebook-1.2)
BuildRequires:  pkgconfig(libedata-book-1.2)
BuildRequires:  pkgconfig(libebook-contacts-1.2)
BuildRequires:  pkgconfig(libportal-gtk4) >= 0.6
BuildRequires:  pkgconfig(libpsl)
BuildRequires:  pkgconfig(nss)
BuildRequires:  pkgconfig(gpgme)
BuildRequires:  pkgconfig(webkitgtk-6.0)
BuildRequires:  pkgconfig(webkitgtk-web-process-extension-6.0)
BuildRequires:  pkgconfig(gdk-pixbuf-2.0)
# Required by the evolution-ews pkg-config files the helper script writes.
BuildRequires:  pkgconfig(libebackend-1.2)
BuildRequires:  pkgconfig(libecal-2.0)
BuildRequires:  pkgconfig(libedata-cal-2.0)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libxml-2.0)

# Stamp links to evolution-ews's private Microsoft 365 library, which has no stable ABI: allow only the
# 3.NN series it was built against. The workflow rebuilds when Fedora updates evolution-ews.
Requires:       evolution-ews-core%{?_isa} >= %{ews_version}
Requires:       evolution-ews-core%{?_isa} < %{ews_next_series}
Requires:       gsettings-desktop-schemas

%description
Stamp is a mail, calendar and contacts client for GNOME, built on
evolution-data-server. This is an unofficial snapshot build of upstream's
main branch (commit %{commit}).

%prep
%setup -q -n %{name}-%{commit}
%setup -q -T -D -a 1 -n %{name}-%{commit}
# Make the evolution-ews headers and pkg-config files, then point them at Fedora's libraries in %%{_libdir}.
python3 build-aux/install-evolution-ews-devel.py --source evolution-ews-%{ews_version} --prefix "$PWD/ews-devel"
sed -i 's|^libdir=.*|libdir=%{_libdir}|' ews-devel/lib/pkgconfig/*.pc

%build
export PKG_CONFIG_PATH="$PWD/ews-devel/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
# devel=false: no "development version" stripes on the window.
%meson -Ddevel=false
%meson_build

%install
%meson_install
%find_lang %{name}

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/org.tabos.stamp.desktop

%files -f %{name}.lang
%license COPYING
%doc README.md CHANGELOG.md
%{_bindir}/stamp
%{_libdir}/stamp/
%{_datadir}/applications/org.tabos.stamp.desktop
%{_datadir}/metainfo/org.tabos.stamp.metainfo.xml
%{_datadir}/glib-2.0/schemas/org.tabos.stamp.gschema.xml
%{_datadir}/icons/hicolor/*/apps/org.tabos.stamp*.svg
