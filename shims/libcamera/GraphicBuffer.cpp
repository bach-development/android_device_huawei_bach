/*
 * Copyright (C) 2026 The Android Open Source Project
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

#include <new>

#include <ui/GraphicBuffer.h>

extern "C" void wrapLegacyGraphicBuffer(
        android::GraphicBuffer* buffer, uint32_t width, uint32_t height,
        android::PixelFormat format, uint32_t usage, uint32_t stride, native_handle_t* handle,
        bool ownsHandle) __asm__("_ZN7android13GraphicBufferC1EjjijjP13native_handleb");

void wrapLegacyGraphicBuffer(android::GraphicBuffer* buffer, uint32_t width, uint32_t height,
                             android::PixelFormat format, uint32_t usage, uint32_t stride,
                             native_handle_t* handle, bool ownsHandle) {
    const auto method =
            ownsHandle ? android::GraphicBuffer::TAKE_HANDLE : android::GraphicBuffer::WRAP_HANDLE;
    new (buffer) android::GraphicBuffer(handle, method, width, height, format, 1,
                                        static_cast<uint64_t>(usage), stride);
}
