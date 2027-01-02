/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { type CreateToasterReturn, Toaster, createToaster } from "@ark-ui/react/toast";
import { CloseLine } from "@ndla/icons";
import {
  IconButton,
  ToastActionTrigger,
  ToastCloseTrigger,
  ToastDescription,
  ToastRoot,
  ToastTitle,
} from "@ndla/primitives";
import { type ReactNode, createContext, useContext } from "react";

const toaster = createToaster({
  placement: "bottom",
  overlap: true,
  gap: 8,
  max: 10,
});

const ToastContext = createContext<CreateToasterReturn | null>(null);

export const useToast = () => {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error("useToast must be used within a ToastProvider");
  }
  return context;
};

interface ToastProviderProps {
  children?: ReactNode;
}

export const ToastProvider = ({ children }: ToastProviderProps) => (
  <ToastContext value={toaster}>
    <Toaster toaster={toaster}>
      {(toast) => (
        <ToastRoot variant="dark">
          {!!toast.title && <ToastTitle>{toast.title}</ToastTitle>}
          <ToastDescription>{toast.description}</ToastDescription>
          {!!toast.action && (
            <ToastActionTrigger asChild>
              <button type="button">{toast.action.label}</button>
            </ToastActionTrigger>
          )}
          <ToastCloseTrigger asChild>
            <IconButton variant="clear">
              <CloseLine />
            </IconButton>
          </ToastCloseTrigger>
        </ToastRoot>
      )}
    </Toaster>
    {children}
  </ToastContext>
);
