/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Image } from "@ndla/primitives";
import { useQuery } from "@tanstack/react-query";
import { imageQueryOptions } from "../../../../modules/image/imageQueries";

interface Props {
  imageId?: string;
  alt?: string;
}

export const SectionBlockImage = ({ imageId, alt }: Props) => {
  const image = useQuery({ ...imageQueryOptions({ id: Number(imageId) }), enabled: !!imageId });
  if (!imageId || !image.data) return null;
  return <Image src={image.data.image.imageUrl} variants={image.data.image.variants} alt={alt ?? ""} />;
};
