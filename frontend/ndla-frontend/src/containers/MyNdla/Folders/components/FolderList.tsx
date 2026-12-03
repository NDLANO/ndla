/**
 * Copyright (c) 2022-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { useTranslation } from "react-i18next";
import { BlockWrapper } from "../../../../components/MyNdla/BlockWrapper";
import { EmptyState } from "../../../../components/MyNdla/EmptyState";
import { SkeletonListIllustration } from "../../../../components/MyNdla/SkeletonListIllustration";
import type { GQLFolderFragment } from "../../../../graphqlTypes";
import { folderId, sharedFolderId } from "../util";
import { FolderWithMenu } from "./FolderWithMenu";

interface Props {
  folders: GQLFolderFragment[];
  isFavorited?: boolean;
  labelledBy: string;
}

export const FolderList = ({ folders, isFavorited, labelledBy }: Props) => {
  const { t } = useTranslation();
  const emptyStateKey = isFavorited ? "sharedFolders" : "folders";

  return folders.length ? (
    <BlockWrapper aria-labelledby={labelledBy}>
      {folders.map((folder) => (
        <FolderWithMenu
          key={isFavorited ? sharedFolderId(folder.id) : folderId(folder.id)}
          folder={folder}
          isFavorited={isFavorited}
        />
      ))}
    </BlockWrapper>
  ) : (
    <EmptyState
      illustration={<SkeletonListIllustration variant="folder" />}
      title={t(`myNdla.emptyState.${emptyStateKey}.title`)}
      description={t(`myNdla.emptyState.${emptyStateKey}.description`)}
    />
  );
};
