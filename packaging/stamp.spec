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
# Fedora ships evolution-ews's libraries but not its headers or pkg-config files; %%prep makes them from this source.
Source1:        https://download.gnome.org/sources/evolution-ews/%{ews_series}/evolution-ews-%{ews_version}.tar.xz
# evolution-ews commit c078b967 "Install development files" (in master after 3.62; Stamp's main expects its layout).
# Only its header include fixes are used here; the workflow copies this file into the sources folder.
Source2:        evolution-ews-install-development-files.patch
# Fills the gaps between libical-glib 4 (what upstream targets) and 3 (Fedora 45); see the file's comment.
Source3:        libical3-compat.h

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  gettext
BuildRequires:  patch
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
BuildRequires:  pkgconfig(libical-glib)
# Required by the evolution-ews pkg-config files %%prep writes.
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
# Recreate what evolution-ews master installs (headers in include/evolution-ews/<library>/ plus a .pc file per
# library), from the %%{ews_version} source with the patch's header fixes. The .pc files follow the patch's
# cmake/evolution-ews.pc.in, and link to Fedora's installed libraries in %%{_libdir}/evolution-ews.
ews=evolution-ews-%{ews_version}
patch -p1 -d "$ews" -i %{SOURCE2}
dev="$PWD/ews-devel"
mkdevel() { # source folder, library name, pkg-config requirements
  mkdir -p "$dev/include/evolution-ews/$2" "$dev/pkgconfig"
  cp -p "$ews/src/$1"/*.h "$dev/include/evolution-ews/$2/"
  cat > "$dev/pkgconfig/$2.pc" <<EOF
prefix=%{_prefix}
libdir=%{_libdir}
privlibdir=%{_libdir}/evolution-ews
includedir=$dev/include/evolution-ews

Name: $2
Description: $2 from evolution-ews %{ews_version}, made for building Stamp
Version: %{ews_version}
Requires: $3
Libs: -L\${privlibdir} -l$2 -Wl,-rpath,\${privlibdir}
Cflags: -I\${includedir}
EOF
}
v=%{ews_version}
mkdevel common evolution-ews-common \
  "camel-1.2 >= $v libedata-cal-2.0 >= $v libedataserver-1.2 >= $v libsoup-3.0"
mkdevel EWS/common evolution-ews \
  "evolution-ews-common = $v camel-1.2 >= $v libebackend-1.2 >= $v libecal-2.0 >= $v libedata-cal-2.0 >= $v libedataserver-1.2 >= $v libsoup-3.0 libxml-2.0"
mkdevel Microsoft365/common evolution-microsoft365 \
  "evolution-ews-common = $v camel-1.2 >= $v libebackend-1.2 >= $v libecal-2.0 >= $v libedata-cal-2.0 >= $v libedataserver-1.2 >= $v libsoup-3.0 json-glib-1.0"
# Upstream requires evolution-ews >= 3.63.1 only because that release first installs .pc files (Stamp issue #254);
# the files above stand in for them, so drop the version check.
sed -i -E "s/dependency\('(evolution-ews|evolution-microsoft365)', *version: *'[^']*'\)/dependency('\1')/" src/meson.build

%build
export PKG_CONFIG_PATH="$PWD/ews-devel/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
# Upstream targets libical-glib 4; with version 3, add libical3-compat.h to every C file.
if [ "$(pkg-config --modversion libical-glib | cut -d. -f1)" -lt 4 ]; then
  export CFLAGS="%{build_cflags} -include %{SOURCE3}"
fi
# devel=false: no "development version" stripes on the window.
# calendar=false: the calendar view needs jbrummer's gnome-calendar fork built as a library; left out for now.
%meson -Ddevel=false -Dcalendar=false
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
