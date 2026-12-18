// clang-format off
/***************************************************************************//**
 * @file
 * @brief Application interface.
 *******************************************************************************
 * # License
 * <b>Copyright 2025 Silicon Laboratories Inc. www.silabs.com</b>
 *******************************************************************************
 *
 * SPDX-License-Identifier: Zlib
 *
 * The licensor of this software is Silicon Laboratories Inc.
 *
 * This software is provided 'as-is', without any express or implied
 * warranty. In no event will the authors be held liable for any damages
 * arising from the use of this software.
 *
 * Permission is granted to anyone to use this software for any purpose,
 * including commercial applications, and to alter it and redistribute it
 * freely, subject to the following restrictions:
 *
 * 1. The origin of this software must not be misrepresented; you must not
 *    claim that you wrote the original software. If you use this software
 *    in a product, an acknowledgment in the product documentation would be
 *    appreciated but is not required.
 * 2. Altered source versions must be plainly marked as such, and must not be
 *    misrepresented as being the original software.
 * 3. This notice may not be removed or altered from any source distribution.
 *
 ******************************************************************************/
// clang-format on
// Adapted from the Silicon Labs bt_ncp example for this bare-metal target.

#ifndef APP_H
#define APP_H

#include <stdbool.h>

// The SDK supplies these hooks in app_bm.c for bare-metal projects.
void app_init_bt(void);
void app_proceed(void);
bool app_is_process_required(void);

// Bare-metal builds have no competing RTOS tasks.
bool app_mutex_acquire(void);
void app_mutex_release(void);

#endif // APP_H
