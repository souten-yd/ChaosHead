#pragma once
// Compatibility include. The former 2x40 bitmap cache is superseded by the
// budgeted, stage-scoped faction+ID loader in Storage.h.
#include "Storage.h"
using Assets = device::Storage;
