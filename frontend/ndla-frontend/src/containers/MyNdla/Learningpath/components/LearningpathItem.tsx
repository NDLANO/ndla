/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { LockLine, LinkMedium, RouteLine } from "@ndla/icons";
import { ListItemContent, type ListItemVariantProps, Text } from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { linkOverlay } from "@ndla/styled-system/patterns";
import { toIntlLanguage } from "@ndla/util";
import { Fragment, type ReactNode, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { MyNdlaListItemHeading, MyNdlaListItemRoot } from "../../../../components/MyNdla/MyNdlaListItem";
import type { GQLMyNdlaLearningpathFragment } from "../../../../graphqlTypes";
import { routes } from "../../../../routeHelpers";
import { LEARNINGPATH_PRIVATE, LEARNINGPATH_SHARED, learningpathListItemId } from "../utils";

const StyledRouteLine = styled(RouteLine, {
  base: {
    flexShrink: "0",
  },
});

const StatusText = styled(Text, {
  base: {
    display: "flex",
    gap: "xxsmall",
    alignItems: "center",
    flexShrink: "0",
  },
});

const TitleWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "4xsmall",
  },
});

const TimestampText = styled(Text, {
  base: {
    mobileWideDown: {
      display: "none",
    },
  },
});

const MenuWrapper = styled("div", {
  base: {
    position: "relative",
  },
});

interface Props {
  learningpath: GQLMyNdlaLearningpathFragment;
  context?: "list" | "standalone";
  menu?: ReactNode;
}
export const LearningpathItem = ({ learningpath, context, menu, ...rest }: Props & ListItemVariantProps) => {
  const { t, i18n } = useTranslation();

  const MaybeWrapper = context === "list" ? "li" : Fragment;

  const createdString = useMemo(() => {
    const TIME_FORMAT = new Intl.DateTimeFormat(toIntlLanguage(i18n.language));
    const created = TIME_FORMAT.format(new Date(learningpath.created));
    return t("myNdla.learningpath.created", { created });
  }, [i18n.language, learningpath.created, t]);

  return (
    <MyNdlaListItemRoot
      {...rest}
      id={learningpathListItemId(learningpath.id)}
      asChild={context === "list"}
      consumeCss={context === "list"}
    >
      <MaybeWrapper>
        <StyledRouteLine />
        <ListItemContent>
          <TitleWrapper>
            <MyNdlaListItemHeading asChild consumeCss css={linkOverlay.raw()}>
              <SafeLink to={routes.myNdla.learningpathEditSteps(learningpath.id)}>{learningpath.title}</SafeLink>
            </MyNdlaListItemHeading>
            <TimestampText textStyle="label.small" color="text.subtle">
              {createdString}
            </TimestampText>
          </TitleWrapper>
          {learningpath.status === LEARNINGPATH_SHARED ? (
            <StatusText textStyle="label.xsmall" color="text.subtle">
              <LinkMedium size="small" />
              {t("myNdla.learningpath.status.shared")}
            </StatusText>
          ) : learningpath.status === LEARNINGPATH_PRIVATE ? (
            <StatusText textStyle="label.xsmall" color="text.subtle">
              <LockLine size="small" />
              {t("myNdla.learningpath.status.private")}
            </StatusText>
          ) : null}
        </ListItemContent>
        {menu ? <MenuWrapper>{menu}</MenuWrapper> : null}
      </MaybeWrapper>
    </MyNdlaListItemRoot>
  );
};
