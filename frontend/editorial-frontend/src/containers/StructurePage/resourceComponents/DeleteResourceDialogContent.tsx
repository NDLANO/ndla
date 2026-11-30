/**
 * Copyright (c) 2025-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { useDialogContext } from "@ark-ui/react/dialog";
import { Button, DialogBody, DialogFooter, DialogHeader, DialogTitle, Text } from "@ndla/primitives";
import type { NodeChild } from "@ndla/types-backend/taxonomy-api";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { DialogCloseButton } from "../../../components/DialogCloseButton";
import { learningpathsWithArticleQueryOptions } from "../../../modules/learningpath/learningpathQueries";
import { deleteNodeConnectionMutationOptions } from "../../../modules/nodes/nodeMutations";
import { getContentUriInfo } from "../../../util/taxonomyHelpers";
import { useTaxonomyVersion } from "../../StructureVersion/TaxonomyVersionProvider";

interface Props {
  resource: NodeChild;
  invalidate: () => void;
}

export const DeleteResourceDialogContent = ({ resource, invalidate }: Props) => {
  const { t } = useTranslation();
  const { setOpen } = useDialogContext();
  const deleteNodeConnectionMutation = useMutation(deleteNodeConnectionMutationOptions());
  const { taxonomyVersion } = useTaxonomyVersion();

  const articleId = useMemo(() => {
    const uriInfo = getContentUriInfo(resource.contentUri ?? undefined);
    return uriInfo?.type === "article" ? uriInfo.id : undefined;
  }, [resource.contentUri]);

  const lpsWithArticleQuery = useQuery({
    ...learningpathsWithArticleQueryOptions(articleId!),
    enabled: !!articleId,
  });

  const onDelete = useCallback(async () => {
    await deleteNodeConnectionMutation.mutateAsync(
      { id: resource.connectionId, taxonomyVersion },
      { onSuccess: () => invalidate() },
    );
    setOpen(false);
  }, [deleteNodeConnectionMutation, invalidate, resource.connectionId, setOpen, taxonomyVersion]);

  return (
    <>
      <DialogHeader>
        <DialogTitle>{t("taxonomy.delete.deleteResource")}</DialogTitle>
        <DialogCloseButton />
      </DialogHeader>
      <DialogBody>
        <Text>{t("taxonomy.resource.confirmDelete")}</Text>
        <Text fontWeight="bold">{t("taxonomy.delete.deletionType.deleteConnection")}</Text>
        {!!deleteNodeConnectionMutation.isError && (
          <Text color="text.error">{t("taxonomy.delete.deletionError.connectionError")}</Text>
        )}
        <Text color="text.error">{}</Text>
      </DialogBody>
      <DialogFooter>
        <Button onClick={() => setOpen(false)} variant="secondary">
          {t("form.abort")}
        </Button>
        <Button
          loading={lpsWithArticleQuery.isLoading || deleteNodeConnectionMutation.isPending}
          onClick={onDelete}
          variant="danger"
        >
          {t("alertDialog.delete")}
        </Button>
      </DialogFooter>
    </>
  );
};
