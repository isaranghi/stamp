/* Stamp's main uses g_autoptr() with libical-glib types. libical-glib 4 defines their cleanup functions; Fedora 45
 * has libical-glib 3, which doesn't. stamp.spec force-includes this header (-include) only when building against
 * libical-glib 3. The __has_include checks skip it where GLib isn't on the include path (meson's own compiler
 * checks); libical-glib's header sits in /usr/include, so it alone is always found.
 * Add a type here if a build fails with "unknown type name 'ICal..._autoptr'". */
#pragma once

#if __has_include(<glib-object.h>) && __has_include(<libical-glib/libical-glib.h>)
/* Same as evolution-data-server's libecal.h: libical-glib 3 refuses to be included without it. */
#define LIBICAL_GLIB_UNSTABLE_API 1
#include <libical-glib/libical-glib.h>
#undef LIBICAL_GLIB_UNSTABLE_API

G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalComponent, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalDuration, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalParameter, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalProperty, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalTime, g_object_unref)
#endif
