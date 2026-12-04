/* Stamp's main uses g_autoptr() with libical-glib types. libical-glib 4 defines their cleanup functions; Fedora 45
 * has libical-glib 3, which doesn't. stamp.spec force-includes this header (-include) only when building against
 * libical-glib 3. __has_include skips it in files built without libical-glib (e.g. the web process extension).
 * Add a type here if a build fails with "unknown type name 'ICal..._autoptr'". */
#pragma once

#if __has_include(<libical-glib/libical-glib.h>)
#include <libical-glib/libical-glib.h>

G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalComponent, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalDuration, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalParameter, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalProperty, g_object_unref)
G_DEFINE_AUTOPTR_CLEANUP_FUNC (ICalTime, g_object_unref)
#endif
