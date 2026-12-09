/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { useMemo } from "react";
import { useTranslation } from "react-i18next";
import { SortSelect, type SortOption } from "./SortSelect";

export const LIST_SORT_FIRST_ADDED = "created";
export const LIST_SORT_LAST_ADDED = "-created";
export const LIST_SORT_NAME_ASC = "title";
export const LIST_SORT_NAME_DESC = "-title";

const listSorts = [LIST_SORT_FIRST_ADDED, LIST_SORT_LAST_ADDED, LIST_SORT_NAME_ASC, LIST_SORT_NAME_DESC] as const;

export type ListSort = (typeof listSorts)[number];

export const parseListSort = (value: string | null): ListSort =>
  listSorts.find((sort) => sort === value) ?? LIST_SORT_LAST_ADDED;

interface Props {
  value: ListSort;
  onChange: (value: ListSort) => void;
}

export const ListSortSelect = ({ value, onChange }: Props) => {
  const { t } = useTranslation();

  const options: SortOption<ListSort>[] = useMemo(
    () => [
      { value: LIST_SORT_FIRST_ADDED, label: t("myNdla.sort.firstAdded") },
      { value: LIST_SORT_LAST_ADDED, label: t("myNdla.sort.lastAdded") },
      { value: LIST_SORT_NAME_ASC, label: t("myNdla.sort.nameAsc") },
      { value: LIST_SORT_NAME_DESC, label: t("myNdla.sort.nameDesc") },
    ],
    [t],
  );

  return <SortSelect value={value} options={options} onValueChange={onChange} />;
};
