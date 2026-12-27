/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Draggable } from "@ndla/icons";
import { ComboboxLabel, FieldErrorMessage, FieldHelper, FieldRoot } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ArticleSummaryV2DTO } from "@ndla/types-backend/article-api";
import { keyBy } from "@ndla/util";
import { useQuery } from "@tanstack/react-query";
import { useField } from "formik";
import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { GenericComboboxInput, GenericComboboxItemContent } from "../../../../components/abstractions/Combobox";
import DndList from "../../../../components/DndList";
import { DragHandle } from "../../../../components/DraggableItem";
import { GenericSearchCombobox } from "../../../../components/Form/GenericSearchCombobox";
import ListResource from "../../../../components/Form/ListResource";
import { articleSearchQueryOptions } from "../../../../modules/article/articleQueries";
import { toEditFrontPageArticle } from "../../../../util/routeHelpers";
import { usePaginatedQuery } from "../../../../util/usePaginatedQuery";

export const MAX_HEADER_LINKS = 3;

const StyledList = styled("ul", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
    listStyle: "none",
  },
});

const HeaderLinksField = () => {
  const { t, i18n } = useTranslation();
  const [field, meta, helpers] = useField<number[]>("headerLinks");
  const { query, delayedQuery, setQuery, page, setPage } = usePaginatedQuery();
  const [initialIds] = useState(field.value);
  const [pickedArticles, setPickedArticles] = useState<ArticleSummaryV2DTO[]>([]);

  const searchQuery = useQuery({
    ...articleSearchQueryOptions({ articleTypes: ["frontpage-article"], license: "all", page, query: delayedQuery }),
    placeholderData: (prev) => prev,
  });

  const initialArticlesQuery = useQuery({
    ...articleSearchQueryOptions({ ids: initialIds, license: "all" }),
    enabled: !!initialIds.length,
  });

  const items = useMemo(() => {
    const articles = keyBy((initialArticlesQuery.data?.results ?? []).concat(pickedArticles), (article) => article.id);
    return field.value.map((id) => ({
      id,
      title: articles[id]?.title.title ?? `${id}`,
      metaImage: articles[id]?.metaImage,
    }));
  }, [field.value, initialArticlesQuery.data?.results, pickedArticles]);

  const isFull = field.value.length >= MAX_HEADER_LINKS;

  return (
    <FieldRoot invalid={!!meta.error}>
      <GenericSearchCombobox
        value={field.value.map((id) => id.toString())}
        closeOnSelect={false}
        selectionBehavior="preserve"
        onValueChange={(details) => {
          const item = details.items[0];
          if (!item) return;
          if (field.value.includes(item.id)) {
            helpers.setValue(field.value.filter((id) => id !== item.id));
          } else if (!isFull) {
            setPickedArticles((prev) => prev.concat(item));
            helpers.setValue(field.value.concat(item.id));
          }
        }}
        items={searchQuery.data?.results ?? []}
        itemToString={(item) => item.title.title}
        itemToValue={(item) => item.id.toString()}
        isItemDisabled={(item) => isFull && !field.value.includes(item.id)}
        inputValue={query}
        isSuccess={searchQuery.isSuccess}
        paginationData={searchQuery.data}
        onInputValueChange={(details) => setQuery(details.inputValue)}
        onPageChange={(details) => setPage(details.page)}
        renderItem={(item) => (
          <GenericComboboxItemContent
            title={item.title.title}
            image={item.metaImage}
            description={item.metaDescription?.metaDescription}
            useFallbackImage
          />
        )}
      >
        <ComboboxLabel>{t("frontpageArticleForm.headerLinks.label")}</ComboboxLabel>
        <FieldHelper>{t("frontpageArticleForm.headerLinks.description", { count: MAX_HEADER_LINKS })}</FieldHelper>
        <GenericComboboxInput
          placeholder={t("frontpageArticleForm.headerLinks.placeholder")}
          isFetching={searchQuery.isFetching}
        />
      </GenericSearchCombobox>
      <StyledList>
        <DndList
          items={items}
          dragHandle={
            <DragHandle aria-label={t("frontpageArticleForm.headerLinks.changeOrder")}>
              <Draggable />
            </DragHandle>
          }
          renderItem={(item) => (
            <ListResource
              key={item.id}
              title={item.title}
              metaImage={item.metaImage}
              url={toEditFrontPageArticle(item.id, i18n.language)}
              isExternal
              onDelete={() => helpers.setValue(field.value.filter((id) => id !== item.id))}
              removeElementTranslation={t("frontpageArticleForm.headerLinks.remove")}
            />
          )}
          onDragEnd={(_, newItems) => helpers.setValue(newItems.map((item) => item.id))}
        />
      </StyledList>
      <FieldErrorMessage>{meta.error}</FieldErrorMessage>
    </FieldRoot>
  );
};

export default HeaderLinksField;
